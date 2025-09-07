from typing import List, Optional, Dict, Any, Union
from pydantic import BaseModel


class ParsedCourse(BaseModel):
    code: str
    title: Optional[str] = None
    credits: Optional[float] = None
    grade: Optional[str] = None
    confidence: float


class ParseTranscriptRequest(BaseModel):
    transcript_text: str


class ParseTranscriptResponse(BaseModel):
    transcript_id: str
    courses: List[ParsedCourse]
    low_confidence: List[int]


class ProgramInfo(BaseModel):
    key: str
    name: str
    gpa_min: Optional[float] = None


class GeneratePlanRequest(BaseModel):
    transcript_id: str
    source_school: str
    target_school: str
    program: Optional[str] = None


class CourseInfo(BaseModel):
    code: str
    title: str
    credits: float


class MappedCourse(BaseModel):
    source: CourseInfo
    target: Optional[CourseInfo] = None
    status: str  # "equivalent", "bucketed", "no_match"
    min_grade_ok: bool
    citation_url: Optional[str] = None


class UnmetRequirement(BaseModel):
    type: str  # "exact", "bucket", "credit_total"
    detail: Dict[str, Any]


class GPARule(BaseModel):
    required: Optional[float] = None
    user_estimate: Optional[float] = None
    ok: Optional[bool] = None


class ResidencyRule(BaseModel):
    min_at_target: int
    est_remaining: int


class SuggestedCourse(BaseModel):
    source_course_code: str
    title: str
    credits: float
    reason: str


class GeneratePlanResponse(BaseModel):
    mapped: List[MappedCourse]
    unmet: List[UnmetRequirement]
    gpa_rule: GPARule
    residency_rule: ResidencyRule
    suggested_next_term: List[SuggestedCourse]
    confidence: float


class ErrorResponse(BaseModel):
    error: Dict[str, Any]


class HealthResponse(BaseModel):
    ok: bool
