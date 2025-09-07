from fastapi import FastAPI, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from sqlmodel import Session
from .db import get_session
from .schemas import (
    ParseTranscriptRequest, ParseTranscriptResponse,
    GeneratePlanRequest, GeneratePlanResponse,
    ProgramInfo, HealthResponse, ErrorResponse
)
from .services.parse import parse_transcript_text
from .services.mapping import map_courses
from .services.rules import evaluate_rules
from .services.plan import generate_next_term_plan, calculate_plan_confidence
from .models import School, Program
from sqlmodel import select

app = FastAPI(title="SUNY Bridge API", version="1.0.0")

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health", response_model=HealthResponse)
def health_check():
    """Health check endpoint."""
    return HealthResponse(ok=True)


@app.post("/api/transcripts/parse", response_model=ParseTranscriptResponse)
def parse_transcript(request: ParseTranscriptRequest, session: Session = Depends(get_session)):
    """Parse transcript text into structured course data."""
    try:
        transcript_id, courses, low_confidence = parse_transcript_text(session, request.transcript_text)
        
        return ParseTranscriptResponse(
            transcript_id=transcript_id,
            courses=courses,
            low_confidence=low_confidence
        )
    except Exception as e:
        raise HTTPException(status_code=400, detail={
            "code": "BAD_INPUT",
            "message": "Failed to parse transcript",
            "detail": str(e)
        })


@app.get("/api/programs", response_model=list[ProgramInfo])
def get_programs(school: str, session: Session = Depends(get_session)):
    """Get programs for a specific school."""
    try:
        school_obj = session.exec(select(School).where(School.key == school)).first()
        if not school_obj:
            raise HTTPException(status_code=404, detail={
                "code": "NOT_FOUND",
                "message": f"School '{school}' not found"
            })
        
        programs = session.exec(
            select(Program).where(Program.school_id == school_obj.id)
        ).all()
        
        return [ProgramInfo(key=p.key, name=p.name, gpa_min=p.gpa_min) for p in programs]
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail={
            "code": "INTERNAL_ERROR",
            "message": "Failed to retrieve programs",
            "detail": str(e)
        })


@app.post("/api/plan", response_model=GeneratePlanResponse)
def generate_plan(request: GeneratePlanRequest, session: Session = Depends(get_session)):
    """Generate transfer plan for a student."""
    try:
        # Validate schools exist
        source_school = session.exec(select(School).where(School.key == request.source_school)).first()
        target_school = session.exec(select(School).where(School.key == request.target_school)).first()
        
        if not source_school:
            raise HTTPException(status_code=404, detail={
                "code": "NOT_FOUND",
                "message": f"Source school '{request.source_school}' not found"
            })
        
        if not target_school:
            raise HTTPException(status_code=404, detail={
                "code": "NOT_FOUND",
                "message": f"Target school '{request.target_school}' not found"
            })
        
        # Validate program exists if specified
        if request.program:
            program = session.exec(
                select(Program).where(
                    Program.school_id == target_school.id,
                    Program.key == request.program
                )
            ).first()
            
            if not program:
                raise HTTPException(status_code=404, detail={
                    "code": "NOT_FOUND",
                    "message": f"Program '{request.program}' not found for school '{request.target_school}'"
                })
        
        # Map courses
        mapped_courses = map_courses(session, request.transcript_id, request.source_school, request.target_school)
        
        # Evaluate rules and requirements
        if request.program:
            unmet_requirements, gpa_rule, residency_rule = evaluate_rules(
                session, request.transcript_id, request.source_school, request.target_school, request.program
            )
        else:
            unmet_requirements = []
            gpa_rule = {"required": None, "user_estimate": None, "ok": None}
            residency_rule = {"min_at_target": 30, "est_remaining": 30}
        
        # Generate next term plan
        if request.program:
            suggested_courses = generate_next_term_plan(
                session, request.transcript_id, request.source_school, request.target_school, request.program, unmet_requirements
            )
        else:
            suggested_courses = []
        
        # Calculate confidence
        confidence = calculate_plan_confidence(mapped_courses, suggested_courses)
        
        return GeneratePlanResponse(
            mapped=mapped_courses,
            unmet=unmet_requirements,
            gpa_rule=gpa_rule,
            residency_rule=residency_rule,
            suggested_next_term=suggested_courses,
            confidence=confidence
        )
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail={
            "code": "INTERNAL_ERROR",
            "message": "Failed to generate plan",
            "detail": str(e)
        })


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
