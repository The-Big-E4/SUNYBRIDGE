import re
import uuid
from typing import List, Dict, Tuple, Optional
from sqlmodel import Session, select
from ..models import Transcript, ParsedCourse as ParsedCourseModel
from ..config import settings


class TranscriptParser:
    def __init__(self):
        # Course code pattern: 2-4 letters, optional space, optional leading zero, 3 digits, optional letter suffix
        self.course_pattern = re.compile(r'([A-Z]{2,4})\s*0?(\d{3}[A-Z]?)', re.IGNORECASE)
        
        # Grade pattern: letter grades with optional +/- modifiers
        self.grade_pattern = re.compile(r'\b([A-F][+-]?)\b', re.IGNORECASE)
        
        # Credit pattern: numbers with optional decimal
        self.credit_pattern = re.compile(r'\b(\d+(?:\.\d+)?)\s*(?:credit|cr|hr|hour)s?\b', re.IGNORECASE)
        
        # Title pattern: look for text between course code and grade/credit
        self.title_pattern = re.compile(r'([A-Z]{2,4}\s*0?\d{3}[A-Z]?)\s+(.+?)(?:\s+[A-F][+-]?\s+\d+(?:\.\d+)?\s*(?:credit|cr|hr|hour)s?|\s+[A-F][+-]?|\s+\d+(?:\.\d+)?\s*(?:credit|cr|hr|hour)s?|$)', re.IGNORECASE)

    def normalize_course_code(self, code: str) -> str:
        """Normalize course code to DEPT ###[A] format."""
        match = self.course_pattern.search(code)
        if match:
            dept = match.group(1).upper()
            number = match.group(2)
            return f"{dept} {number}"
        return code.upper()

    def extract_grade(self, text: str) -> Optional[str]:
        """Extract grade from text."""
        matches = self.grade_pattern.findall(text)
        if matches:
            return matches[0].upper()
        return None

    def extract_credits(self, text: str) -> Optional[float]:
        """Extract credit hours from text."""
        matches = self.credit_pattern.findall(text)
        if matches:
            return float(matches[0])
        return None

    def calculate_confidence(self, code: str, title: Optional[str], credits: Optional[float], grade: Optional[str]) -> float:
        """Calculate confidence score for parsed course."""
        confidence = 0.0
        
        # Course code is required
        if code and self.course_pattern.search(code):
            confidence += 0.4
        else:
            return 0.0
        
        # Title adds confidence
        if title and len(title.strip()) > 3:
            confidence += 0.3
        
        # Credits add confidence
        if credits and 0.5 <= credits <= 6.0:
            confidence += 0.2
        
        # Grade adds confidence
        if grade and grade.upper() in settings.GRADE_MAP or grade.upper() in settings.NON_GPA_GRADES:
            confidence += 0.1
        
        return min(confidence, 1.0)

    def parse_transcript(self, text: str) -> List[Dict]:
        """Parse transcript text into structured course data."""
        lines = text.split('\n')
        courses = []
        
        for line in lines:
            line = line.strip()
            if not line:
                continue
            
            # Extract course code
            code_match = self.course_pattern.search(line)
            if not code_match:
                continue
            
            code = self.normalize_course_code(code_match.group(0))
            
            # Extract title
            title_match = self.title_pattern.search(line)
            title = title_match.group(2).strip() if title_match else None
            
            # Extract grade
            grade = self.extract_grade(line)
            
            # Extract credits
            credits = self.extract_credits(line)
            
            # Calculate confidence
            confidence = self.calculate_confidence(code, title, credits, grade)
            
            courses.append({
                'code': code,
                'title': title,
                'credits': credits,
                'grade': grade,
                'confidence': confidence
            })
        
        return courses

    def save_transcript(self, session: Session, text: str, courses: List[Dict]) -> str:
        """Save transcript and parsed courses to database."""
        transcript_id = str(uuid.uuid4())
        
        # Save transcript
        transcript = Transcript(id=transcript_id, raw_text=text)
        session.add(transcript)
        
        # Save parsed courses
        for course_data in courses:
            parsed_course = ParsedCourseModel(
                transcript_id=transcript_id,
                code=course_data['code'],
                title=course_data['title'],
                credits=course_data['credits'],
                grade=course_data['grade'],
                confidence=course_data['confidence']
            )
            session.add(parsed_course)
        
        session.commit()
        return transcript_id


def parse_transcript_text(session: Session, text: str) -> Tuple[str, List[Dict], List[int]]:
    """Parse transcript text and return results."""
    parser = TranscriptParser()
    courses = parser.parse_transcript(text)
    
    # Find low confidence courses
    low_confidence = [i for i, course in enumerate(courses) if course['confidence'] < 0.8]
    
    # Save to database
    transcript_id = parser.save_transcript(session, text, courses)
    
    return transcript_id, courses, low_confidence
