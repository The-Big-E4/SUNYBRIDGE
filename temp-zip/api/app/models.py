from sqlmodel import SQLModel, Field, Relationship
from typing import Optional, List, Dict, Any
from datetime import datetime
import uuid


class School(SQLModel, table=True):
    __tablename__ = "schools"
    
    id: Optional[int] = Field(default=None, primary_key=True)
    key: str = Field(unique=True, index=True)
    name: str
    created_at: datetime = Field(default_factory=datetime.utcnow)
    
    programs: List["Program"] = Relationship(back_populates="school")
    courses: List["Course"] = Relationship(back_populates="school")
    equivalencies_source: List["Equivalency"] = Relationship(back_populates="source_school")
    equivalencies_target: List["Equivalency"] = Relationship(back_populates="target_school")


class Program(SQLModel, table=True):
    __tablename__ = "programs"
    
    id: Optional[int] = Field(default=None, primary_key=True)
    school_id: int = Field(foreign_key="schools.id")
    key: str = Field(index=True)
    name: str
    gpa_min: Optional[float] = None
    created_at: datetime = Field(default_factory=datetime.utcnow)
    
    school: School = Relationship(back_populates="programs")
    requirements: List["ProgramRequirement"] = Relationship(back_populates="program")


class Course(SQLModel, table=True):
    __tablename__ = "courses"
    
    id: Optional[int] = Field(default=None, primary_key=True)
    school_id: int = Field(foreign_key="schools.id")
    code: str = Field(index=True)
    title: str
    credits: float
    created_at: datetime = Field(default_factory=datetime.utcnow)
    
    school: School = Relationship(back_populates="courses")
    equivalencies_source: List["Equivalency"] = Relationship(back_populates="source_course")
    equivalencies_target: List["Equivalency"] = Relationship(back_populates="target_course")
    
    __table_args__ = (
        {"extend_existing": True},
    )


class Equivalency(SQLModel, table=True):
    __tablename__ = "equivalencies"
    
    id: Optional[int] = Field(default=None, primary_key=True)
    source_school_id: int = Field(foreign_key="schools.id")
    target_school_id: int = Field(foreign_key="schools.id")
    source_course_id: int = Field(foreign_key="courses.id")
    target_course_id: int = Field(foreign_key="courses.id")
    min_grade: Optional[str] = None
    source_url: Optional[str] = None
    created_at: datetime = Field(default_factory=datetime.utcnow)
    
    source_school: School = Relationship(back_populates="equivalencies_source")
    target_school: School = Relationship(back_populates="equivalencies_target")
    source_course: Course = Relationship(back_populates="equivalencies_source")
    target_course: Course = Relationship(back_populates="equivalencies_target")


class ProgramRequirement(SQLModel, table=True):
    __tablename__ = "program_requirements"
    
    id: Optional[int] = Field(default=None, primary_key=True)
    program_id: int = Field(foreign_key="programs.id")
    requirement_type: str  # exact, bucket, credit_total
    payload_json: Dict[str, Any] = Field(sa_column_kwargs={"type_": "JSON"})
    created_at: datetime = Field(default_factory=datetime.utcnow)
    
    program: Program = Relationship(back_populates="requirements")


class Transcript(SQLModel, table=True):
    __tablename__ = "transcripts"
    
    id: Optional[str] = Field(default_factory=lambda: str(uuid.uuid4()), primary_key=True)
    raw_text: str
    created_at: datetime = Field(default_factory=datetime.utcnow)


class ParsedCourse(SQLModel, table=True):
    __tablename__ = "parsed_courses"
    
    id: Optional[int] = Field(default=None, primary_key=True)
    transcript_id: str = Field(foreign_key="transcripts.id")
    code: str
    title: Optional[str] = None
    credits: Optional[float] = None
    grade: Optional[str] = None
    confidence: float = Field(default=0.0)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    
    transcript: Transcript = Relationship()
