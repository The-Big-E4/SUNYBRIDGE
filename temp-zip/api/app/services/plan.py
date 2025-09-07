from typing import List, Dict, Optional
from sqlmodel import Session, select, and_
from ..models import School, Course, ParsedCourse as ParsedCourseModel
from ..config import settings


def get_unmet_exact_courses(unmet_requirements: List[Dict]) -> List[str]:
    """Extract exact course codes from unmet requirements."""
    exact_courses = []
    for req in unmet_requirements:
        if req['type'] == 'exact':
            exact_courses.append(req['detail']['required_course'])
    return exact_courses


def get_bucket_courses_needed(unmet_requirements: List[Dict]) -> List[Dict]:
    """Extract bucket courses needed from unmet requirements."""
    bucket_courses = []
    for req in unmet_requirements:
        if req['type'] == 'bucket':
            bucket_info = req['detail']['bucket_info']
            bucket_courses.append({
                'bucket_name': req['detail']['bucket_name'],
                'required_credits': req['detail']['required_credits'],
                'earned_credits': req['detail']['earned_credits'],
                'courses': bucket_info.get('courses', [])
            })
    return bucket_courses


def find_courses_for_exact_requirements(session: Session, source_school_key: str, exact_courses: List[str]) -> List[Dict]:
    """Find source school courses that could satisfy exact requirements."""
    school = session.exec(select(School).where(School.key == source_school_key)).first()
    if not school:
        return []
    
    # Get all courses from source school
    all_courses = session.exec(select(Course).where(Course.school_id == school.id)).all()
    
    suggested_courses = []
    for course in all_courses:
        # Check if this course could potentially transfer to any of the exact requirements
        # This is a simplified heuristic - in reality, you'd check equivalencies
        course_code_upper = course.code.upper()
        course_title_lower = course.title.lower()
        
        for exact_course in exact_courses:
            exact_upper = exact_course.upper()
            
            # Simple matching logic
            if (course_code_upper == exact_upper or 
                course_code_upper.replace(' ', '') == exact_upper.replace(' ', '') or
                any(keyword in course_title_lower for keyword in exact_course.lower().split())):
                
                suggested_courses.append({
                    'course': course,
                    'reason': f"satisfies exact requirement {exact_course}",
                    'priority': 1  # High priority for exact matches
                })
                break
    
    return suggested_courses


def find_courses_for_buckets(session: Session, source_school_key: str, bucket_courses: List[Dict]) -> List[Dict]:
    """Find source school courses that could satisfy bucket requirements."""
    school = session.exec(select(School).where(School.key == source_school_key)).first()
    if not school:
        return []
    
    all_courses = session.exec(select(Course).where(Course.school_id == school.id)).all()
    
    suggested_courses = []
    for course in all_courses:
        course_code_upper = course.code.upper()
        course_title_lower = course.title.lower()
        
        for bucket_info in bucket_courses:
            bucket_name = bucket_info['bucket_name']
            bucket_map = settings.BUCKET_MAP.get(bucket_name, {})
            
            # Check if course matches bucket criteria
            title_match = any(keyword in course_title_lower for keyword in bucket_map.get('titles', []))
            code_match = any(course_code_upper.startswith(prefix) for prefix in bucket_map.get('codes', []))
            
            if title_match or code_match:
                suggested_courses.append({
                    'course': course,
                    'reason': f"fills {bucket_name} bucket requirement",
                    'priority': 2  # Medium priority for bucket matches
                })
                break
    
    return suggested_courses


def apply_prerequisite_ordering(courses: List[Dict]) -> List[Dict]:
    """Apply prerequisite ordering to suggested courses."""
    ordered_courses = []
    remaining_courses = courses.copy()
    
    while remaining_courses:
        # Find courses with no unmet prerequisites
        ready_courses = []
        for course_info in remaining_courses:
            course_code = course_info['course'].code
            prereqs = settings.PREREQ_MAP.get(course_code, [])
            
            # Check if all prerequisites are already in ordered_courses
            prereq_met = True
            for prereq in prereqs:
                if not any(ordered['course'].code == prereq for ordered in ordered_courses):
                    prereq_met = False
                    break
            
            if prereq_met:
                ready_courses.append(course_info)
        
        if not ready_courses:
            # If no courses are ready, add the first one anyway
            ready_courses = [remaining_courses[0]]
        
        # Sort by priority and add to ordered list
        ready_courses.sort(key=lambda x: x['priority'])
        ordered_courses.extend(ready_courses)
        
        # Remove added courses from remaining
        for course_info in ready_courses:
            remaining_courses.remove(course_info)
    
    return ordered_courses


def generate_next_term_plan(session: Session, transcript_id: str, source_school_key: str, target_school_key: str, program_key: str, unmet_requirements: List[Dict]) -> List[Dict]:
    """Generate suggested next term plan."""
    # Get exact courses needed
    exact_courses = get_unmet_exact_courses(unmet_requirements)
    
    # Get bucket courses needed
    bucket_courses = get_bucket_courses_needed(unmet_requirements)
    
    # Find courses for exact requirements
    exact_suggestions = find_courses_for_exact_requirements(session, source_school_key, exact_courses)
    
    # Find courses for bucket requirements
    bucket_suggestions = find_courses_for_buckets(session, source_school_key, bucket_courses)
    
    # Combine and order by priority
    all_suggestions = exact_suggestions + bucket_suggestions
    
    # Apply prerequisite ordering
    ordered_suggestions = apply_prerequisite_ordering(all_suggestions)
    
    # Select courses to total 12-16 credits
    selected_courses = []
    total_credits = 0.0
    target_credits = 14.0  # Aim for 14 credits
    
    for suggestion in ordered_suggestions:
        course = suggestion['course']
        if total_credits + course.credits <= 16.0:  # Don't exceed 16 credits
            selected_courses.append({
                'source_course_code': course.code,
                'title': course.title,
                'credits': course.credits,
                'reason': suggestion['reason']
            })
            total_credits += course.credits
            
            if total_credits >= 12.0:  # At least 12 credits
                break
    
    return selected_courses


def calculate_plan_confidence(mapped_courses: List[Dict], suggested_courses: List[Dict]) -> float:
    """Calculate confidence score for the generated plan."""
    if not mapped_courses:
        return 0.0
    
    # Base confidence on successful mappings
    successful_mappings = sum(1 for mapped in mapped_courses if mapped['status'] in ['equivalent', 'bucketed'])
    mapping_confidence = successful_mappings / len(mapped_courses)
    
    # Boost confidence if we have good suggestions
    suggestion_confidence = min(1.0, len(suggested_courses) / 4.0)  # 4 courses = full confidence
    
    return (mapping_confidence + suggestion_confidence) / 2.0
