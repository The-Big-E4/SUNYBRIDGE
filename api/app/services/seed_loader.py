
import csv
import json
import os
from typing import Dict, Any
from sqlmodel import Session, select
from ..db import engine
from ..models import School, Program, Course, Equivalency, ProgramRequirement


def load_schools(session: Session) -> Dict[str, int]:
    """Load schools from CSV and return mapping of key to ID."""
    schools = {}
    csv_path = os.path.join(os.path.dirname(__file__), "../../../db/seed/schools.csv")
    
    with open(csv_path, 'r') as f:
        reader = csv.DictReader(f)
        for row in reader:
            school = School(key=row['key'], name=row['name'])
            session.add(school)
            session.commit()
            session.refresh(school)
            schools[row['key']] = school.id
    
    return schools


def load_programs(session: Session, schools: Dict[str, int]):
    """Load programs from CSV."""
    csv_path = os.path.join(os.path.dirname(__file__), "../../../db/seed/programs.csv")
    
    with open(csv_path, 'r') as f:
        reader = csv.DictReader(f)
        for row in reader:
            gpa_min = float(row['gpa_min']) if row['gpa_min'] else None
            program = Program(
                school_id=schools[row['school_key']],
                key=row['key'],
                name=row['name'],
                gpa_min=gpa_min
            )
            session.add(program)
    
    session.commit()


def load_courses(session: Session, schools: Dict[str, int]):
    """Load courses from CSV."""
    csv_path = os.path.join(os.path.dirname(__file__), "../../../db/seed/courses.csv")
    
    with open(csv_path, 'r') as f:
        reader = csv.DictReader(f)
        for row in reader:
            course = Course(
                school_id=schools[row['school_key']],
                code=row['code'],
                title=row['title'],
                credits=float(row['credits'])
            )
            session.add(course)
    
    session.commit()


def load_equivalencies(session: Session, schools: Dict[str, int]):
    """Load equivalencies from CSV."""
    csv_path = os.path.join(os.path.dirname(__file__), "../../../db/seed/equivalencies.csv")
    
    # Get course mappings
    course_mappings = {}
    for school_key, school_id in schools.items():
        courses = session.exec(select(Course).where(Course.school_id == school_id)).all()
        for course in courses:
            course_mappings[(school_key, course.code)] = course.id
    
    with open(csv_path, 'r') as f:
        reader = csv.DictReader(f)
        for row in reader:
            source_course_id = course_mappings.get((row['source_school_key'], row['source_course_code']))
            target_course_id = course_mappings.get((row['target_school_key'], row['target_course_code']))
            
            if source_course_id and target_course_id:
                equivalency = Equivalency(
                    source_school_id=schools[row['source_school_key']],
                    target_school_id=schools[row['target_school_key']],
                    source_course_id=source_course_id,
                    target_course_id=target_course_id,
                    min_grade=row['min_grade'],
                    source_url=row['source_url']
                )
                session.add(equivalency)
    
    session.commit()


def load_program_requirements(session: Session, schools: Dict[str, int]):
    """Load program requirements from CSV."""
    csv_path = os.path.join(os.path.dirname(__file__), "../../../db/seed/program_requirements.csv")
    
    # Get program mappings
    program_mappings = {}
    for school_key, school_id in schools.items():
        programs = session.exec(select(Program).where(Program.school_id == school_id)).all()
        for program in programs:
            program_mappings[(school_key, program.key)] = program.id
    
    with open(csv_path, 'r') as f:
        reader = csv.DictReader(f)
        for row in reader:
            program_id = program_mappings.get((row['school_key'], row['program_key']))
            if program_id:
                payload = json.loads(row['payload_json'])
                requirement = ProgramRequirement(
                    program_id=program_id,
                    requirement_type=row['requirement_type'],
                    payload_json=payload
                )
                session.add(requirement)
    
    session.commit()


def seed_database():
    """Load all seed data into the database."""
    with Session(engine) as session:
        print("Loading schools...")
        schools = load_schools(session)
        print(f"Loaded {len(schools)} schools")
        
        print("Loading programs...")
        load_programs(session, schools)
        print("Programs loaded")
        
        print("Loading courses...")
        load_courses(session, schools)
        print("Courses loaded")
        
        print("Loading equivalencies...")
        load_equivalencies(session, schools)
        print("Equivalencies loaded")
        
        print("Loading program requirements...")
        load_program_requirements(session, schools)
        print("Program requirements loaded")
        
        print("Database seeding completed!")


if __name__ == "__main__":
    seed_database()


