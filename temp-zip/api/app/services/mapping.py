from typing import List, Dict, Optional, Tuple
from sqlmodel import Session, select, and_
from ..models import School, Course, Equivalency, ParsedCourse as ParsedCourseModel
from ..config import settings


def get_grade_value(grade: str) -> float:
    """Convert grade to numeric value."""
    if grade and grade.upper() in settings.GRADE_MAP:
        return settings.GRADE_MAP[grade.upper()]
    return 0.0


def check_min_grade(grade: str, min_grade: str) -> bool:
    """Check if grade meets minimum requirement."""
    if not grade or not min_grade:
        return True
    
    grade_val = get_grade_value(grade)
    min_val = get_grade_value(min_grade)
    
    return grade_val >= min_val


def find_direct_equivalency(session: Session, source_school_id: int, target_school_id: int, course_code: str) -> Optional[Dict]:
    """Find direct equivalency for a course."""
    # Get source course
    source_course = session.exec(
        select(Course).where(
            and_(Course.school_id == source_school_id, Course.code == course_code)
        )
    ).first()
    
    if not source_course:
        return None
    
    # Get equivalency
    equivalency = session.exec(
        select(Equivalency).where(
            and_(
                Equivalency.source_school_id == source_school_id,
                Equivalency.target_school_id == target_school_id,
                Equivalency.source_course_id == source_course.id
            )
        )
    ).first()
    
    if not equivalency:
        return None
    
    # Get target course
    target_course = session.get(Course, equivalency.target_course_id)
    
    return {
        'source_course': source_course,
        'target_course': target_course,
        'equivalency': equivalency
    }


def infer_bucket_mapping(course_code: str, course_title: Optional[str], target_school_id: int, session: Session) -> Optional[Dict]:
    """Infer bucket mapping for a course."""
    if not course_title:
        return None
    
    title_lower = course_title.lower()
    code_upper = course_code.upper()
    
    # Check each bucket
    for bucket_name, bucket_info in settings.BUCKET_MAP.items():
        # Check title matches
        title_match = any(keyword in title_lower for keyword in bucket_info['titles'])
        
        # Check code matches
        code_match = any(code_upper.startswith(prefix) for prefix in bucket_info['codes'])
        
        if title_match or code_match:
            # Find a course in the target school that matches this bucket
            target_courses = session.exec(
                select(Course).where(Course.school_id == target_school_id)
            ).all()
            
            for target_course in target_courses:
                target_title_lower = target_course.title.lower()
                target_code_upper = target_course.code.upper()
                
                # Check if target course matches the same bucket
                target_title_match = any(keyword in target_title_lower for keyword in bucket_info['titles'])
                target_code_match = any(target_code_upper.startswith(prefix) for prefix in bucket_info['codes'])
                
                if target_title_match or target_code_match:
                    return {
                        'target_course': target_course,
                        'bucket': bucket_name,
                        'confidence': 0.7  # Lower confidence for inferred mappings
                    }
    
    return None


def map_courses(session: Session, transcript_id: str, source_school_key: str, target_school_key: str) -> List[Dict]:
    """Map courses from source to target school."""
    # Get school IDs
    source_school = session.exec(select(School).where(School.key == source_school_key)).first()
    target_school = session.exec(select(School).where(School.key == target_school_key)).first()
    
    if not source_school or not target_school:
        return []
    
    # Get parsed courses
    parsed_courses = session.exec(
        select(ParsedCourseModel).where(ParsedCourseModel.transcript_id == transcript_id)
    ).all()
    
    mapped_courses = []
    
    for parsed_course in parsed_courses:
        # Try direct equivalency first
        direct_match = find_direct_equivalency(
            session, source_school.id, target_school.id, parsed_course.code
        )
        
        if direct_match:
            # Direct match found
            target_course = direct_match['target_course']
            equivalency = direct_match['equivalency']
            
            min_grade_ok = check_min_grade(parsed_course.grade, equivalency.min_grade)
            
            mapped_courses.append({
                'source': {
                    'code': parsed_course.code,
                    'title': parsed_course.title,
                    'credits': parsed_course.credits,
                    'grade': parsed_course.grade
                },
                'target': {
                    'code': target_course.code,
                    'title': target_course.title,
                    'credits': target_course.credits
                },
                'status': 'equivalent',
                'min_grade_ok': min_grade_ok,
                'citation_url': equivalency.source_url
            })
        else:
            # Try bucket inference
            bucket_match = infer_bucket_mapping(
                parsed_course.code, parsed_course.title, target_school.id, session
            )
            
            if bucket_match:
                target_course = bucket_match['target_course']
                
                mapped_courses.append({
                    'source': {
                        'code': parsed_course.code,
                        'title': parsed_course.title,
                        'credits': parsed_course.credits,
                        'grade': parsed_course.grade
                    },
                    'target': {
                        'code': target_course.code,
                        'title': target_course.title,
                        'credits': target_course.credits
                    },
                    'status': 'bucketed',
                    'min_grade_ok': True,  # Assume OK for bucket matches
                    'citation_url': None
                })
            else:
                # No match found
                mapped_courses.append({
                    'source': {
                        'code': parsed_course.code,
                        'title': parsed_course.title,
                        'credits': parsed_course.credits,
                        'grade': parsed_course.grade
                    },
                    'target': None,
                    'status': 'no_match',
                    'min_grade_ok': False,
                    'citation_url': None
                })
    
    return mapped_courses
