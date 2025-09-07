
from typing import List, Dict, Optional, Tuple
from sqlmodel import Session, select, and_
from ..models import School, Program, ProgramRequirement, ParsedCourse as ParsedCourseModel
from ..config import settings


def calculate_gpa(parsed_courses: List[ParsedCourseModel]) -> float:
    """Calculate GPA from parsed courses."""
    total_points = 0.0
    total_credits = 0.0
    
    for course in parsed_courses:
        if course.grade and course.grade.upper() in settings.GRADE_MAP and course.credits:
            grade_points = settings.GRADE_MAP[course.grade.upper()]
            total_points += grade_points * course.credits
            total_credits += course.credits
    
    return total_points / total_credits if total_credits > 0 else 0.0


def get_program_requirements(session: Session, school_key: str, program_key: str) -> List[Dict]:
    """Get program requirements for a school and program."""
    school = session.exec(select(School).where(School.key == school_key)).first()
    if not school:
        return []
    
    program = session.exec(
        select(Program).where(
            and_(Program.school_id == school.id, Program.key == program_key)
        )
    ).first()
    if not program:
        return []
    
    requirements = session.exec(
        select(ProgramRequirement).where(ProgramRequirement.program_id == program.id)
    ).all()
    
    return [req.payload_json for req in requirements]


def check_exact_requirements(mapped_courses: List[Dict], requirements: List[Dict]) -> List[Dict]:
    """Check exact course requirements."""
    unmet = []
    
    for req in requirements:
        if req.get('type') == 'exact':
            required_courses = req.get('courses', [])
            met_courses = set()
            
            for mapped in mapped_courses:
                if mapped['status'] == 'equivalent' and mapped['target']:
                    if mapped['target']['code'] in required_courses:
                        met_courses.add(mapped['target']['code'])
            
            for required_course in required_courses:
                if required_course not in met_courses:
                    unmet.append({
                        'type': 'exact',
                        'detail': {
                            'required_course': required_course,
                            'requirement': req
                        }
                    })
    
    return unmet


def check_bucket_requirements(mapped_courses: List[Dict], requirements: List[Dict]) -> List[Dict]:
    """Check bucket requirements."""
    unmet = []
    
    for req in requirements:
        if req.get('type') == 'bucket':
            for bucket_name, bucket_info in req.items():
                if bucket_name == 'type':
                    continue
                
                required_credits = bucket_info.get('credits_required', 0)
                earned_credits = 0.0
                
                for mapped in mapped_courses:
                    if mapped['status'] in ['equivalent', 'bucketed'] and mapped['target']:
                        # Check if this course satisfies the bucket
                        if self._course_satisfies_bucket(mapped['target'], bucket_info):
                            earned_credits += mapped['target']['credits']
                
                if earned_credits < required_credits:
                    unmet.append({
                        'type': 'bucket',
                        'detail': {
                            'bucket_name': bucket_name,
                            'required_credits': required_credits,
                            'earned_credits': earned_credits,
                            'bucket_info': bucket_info
                        }
                    })
    
    return unmet


def _course_satisfies_bucket(course: Dict, bucket_info: Dict) -> bool:
    """Check if a course satisfies a bucket requirement."""
    course_code = course['code'].upper()
    course_title = course['title'].lower()
    
    # Check if course is in the bucket's course list
    bucket_courses = bucket_info.get('courses', [])
    for bucket_course in bucket_courses:
        if course_code == bucket_course.upper():
            return True
    
    # Check if course matches bucket criteria
    bucket_name = bucket_info.get('bucket_name', '')
    bucket_map = settings.BUCKET_MAP.get(bucket_name, {})
    if bucket_map:
        # Check title matches
        title_match = any(keyword in course_title for keyword in bucket_map.get('titles', []))
        
        # Check code matches
        code_match = any(course_code.startswith(prefix) for prefix in bucket_map.get('codes', []))
        
        if title_match or code_match:
            return True
    
    return False


def check_credit_requirements(mapped_courses: List[Dict], requirements: List[Dict]) -> List[Dict]:
    """Check total credit requirements."""
    unmet = []
    
    for req in requirements:
        if req.get('type') == 'credit_total':
            total_required = req.get('total_credits', 120)
            total_earned = sum(
                mapped['target']['credits'] for mapped in mapped_courses
                if mapped['status'] in ['equivalent', 'bucketed'] and mapped['target']
            )
            
            if total_earned < total_required:
                unmet.append({
                    'type': 'credit_total',
                    'detail': {
                        'required_credits': total_required,
                        'earned_credits': total_earned,
                        'requirement': req
                    }
                })
    
    return unmet


def calculate_residency_remaining(mapped_courses: List[Dict], requirements: List[Dict]) -> int:
    """Calculate remaining residency credits needed."""
    # Get residency requirement from program requirements
    residency_required = settings.DEFAULT_RESIDENCY_CREDITS
    
    for req in requirements:
        if req.get('type') == 'credit_total':
            residency_required = req.get('residency_credits', settings.DEFAULT_RESIDENCY_CREDITS)
            break
    
    # Calculate credits earned at target school
    target_credits = sum(
        mapped['target']['credits'] for mapped in mapped_courses
        if mapped['status'] in ['equivalent', 'bucketed'] and mapped['target']
    )
    
    return max(0, residency_required - target_credits)


def evaluate_rules(session: Session, transcript_id: str, source_school_key: str, target_school_key: str, program_key: str) -> Tuple[List[Dict], Dict, Dict]:
    """Evaluate all program rules and requirements."""
    # Get parsed courses
    parsed_courses = session.exec(
        select(ParsedCourseModel).where(ParsedCourseModel.transcript_id == transcript_id)
    ).all()
    
    # Get program requirements
    requirements = get_program_requirements(session, target_school_key, program_key)
    
    # Map courses
    from .mapping import map_courses
    mapped_courses = map_courses(session, transcript_id, source_school_key, target_school_key)
    
    # Check requirements
    exact_unmet = check_exact_requirements(mapped_courses, requirements)
    bucket_unmet = check_bucket_requirements(mapped_courses, requirements)
    credit_unmet = check_credit_requirements(mapped_courses, requirements)
    
    all_unmet = exact_unmet + bucket_unmet + credit_unmet
    
    # Calculate GPA
    user_gpa = calculate_gpa(parsed_courses)
    
    # Get program GPA requirement
    school = session.exec(select(School).where(School.key == target_school_key)).first()
    program = session.exec(
        select(Program).where(
            and_(Program.school_id == school.id, Program.key == program_key)
        )
    ).first()
    
    gpa_rule = {
        'required': program.gpa_min if program else None,
        'user_estimate': user_gpa,
        'ok': user_gpa >= program.gpa_min if program and program.gpa_min else None
    }
    
    # Calculate residency
    residency_remaining = calculate_residency_remaining(mapped_courses, requirements)
    residency_rule = {
        'min_at_target': settings.DEFAULT_RESIDENCY_CREDITS,
        'est_remaining': residency_remaining
    }
    
    return all_unmet, gpa_rule, residency_rule
