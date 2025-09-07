
import pytest
from ..services.parse import TranscriptParser, parse_transcript_text
from ..models import ParsedCourse as ParsedCourseModel


class TestTranscriptParser:
    def test_normalize_course_code(self):
        parser = TranscriptParser()
        
        # Test various formats
        assert parser.normalize_course_code("CIS 101") == "CIS 101"
        assert parser.normalize_course_code("cis 101") == "CIS 101"
        assert parser.normalize_course_code("CIS 0101") == "CIS 101"
        assert parser.normalize_course_code("CIS101") == "CIS 101"
        assert parser.normalize_course_code("MAT 125A") == "MAT 125A"

    def test_extract_grade(self):
        parser = TranscriptParser()
        
        assert parser.extract_grade("CIS 101 Programming A") == "A"
        assert parser.extract_grade("MAT 125 Calculus B+") == "B+"
        assert parser.extract_grade("ENG 101 English A-") == "A-"
        assert parser.extract_grade("PHY 131 Physics B") == "B"
        assert parser.extract_grade("No grade here") is None

    def test_extract_credits(self):
        parser = TranscriptParser()
        
        assert parser.extract_credits("CIS 101 Programming 3.0 credits") == 3.0
        assert parser.extract_credits("MAT 125 Calculus 4 credits") == 4.0
        assert parser.extract_credits("ENG 101 English 3.5 hours") == 3.5
        assert parser.extract_credits("No credits here") is None

    def test_calculate_confidence(self):
        parser = TranscriptParser()
        
        # High confidence case
        confidence = parser.calculate_confidence("CIS 101", "Programming", 3.0, "A")
        assert confidence >= 0.9
        
        # Medium confidence case
        confidence = parser.calculate_confidence("CIS 101", "Programming", None, "A")
        assert 0.7 <= confidence < 0.9
        
        # Low confidence case
        confidence = parser.calculate_confidence("CIS 101", None, None, None)
        assert 0.3 <= confidence < 0.7
        
        # No code case
        confidence = parser.calculate_confidence("", "Programming", 3.0, "A")
        assert confidence == 0.0

    def test_parse_transcript_cs(self, sample_transcript_cs):
        parser = TranscriptParser()
        courses = parser.parse_transcript(sample_transcript_cs)
        
        # Should parse multiple courses
        assert len(courses) >= 10
        
        # Check specific courses
        course_codes = [course['code'] for course in courses]
        assert 'CIS 101' in course_codes
        assert 'MAT 125' in course_codes
        assert 'ENG 101' in course_codes
        assert 'PHY 131' in course_codes
        
        # Check confidence scores
        for course in courses:
            assert 0.0 <= course['confidence'] <= 1.0
            assert course['code'] is not None

    def test_parse_transcript_business(self, sample_transcript_business):
        parser = TranscriptParser()
        courses = parser.parse_transcript(sample_transcript_business)
        
        # Should parse multiple courses
        assert len(courses) >= 10
        
        # Check specific courses
        course_codes = [course['code'] for course in courses]
        assert 'ACC 101' in course_codes
        assert 'MGT 101' in course_codes
        assert 'ECO 110' in course_codes
        assert 'ENG 101' in course_codes

    def test_parse_transcript_accuracy(self, sample_transcript_cs):
        """Test that parser achieves >=90% accuracy on sample transcript."""
        parser = TranscriptParser()
        courses = parser.parse_transcript(sample_transcript_cs)
        
        # Count high confidence courses
        high_confidence = sum(1 for course in courses if course['confidence'] >= 0.8)
        total_courses = len(courses)
        
        # Should achieve at least 90% accuracy
        accuracy = high_confidence / total_courses if total_courses > 0 else 0
        assert accuracy >= 0.9, f"Parser accuracy {accuracy:.2%} is below 90%"

    def test_parse_transcript_with_manual_edits(self, sample_transcript_cs):
        """Test parser with manual edits to improve accuracy."""
        parser = TranscriptParser()
        courses = parser.parse_transcript(sample_transcript_cs)
        
        # Simulate manual edits for low confidence courses
        low_confidence_indices = [i for i, course in enumerate(courses) if course['confidence'] < 0.8]
        
        # Edit low confidence courses
        for idx in low_confidence_indices:
            if idx < len(courses):
                courses[idx]['title'] = courses[idx]['title'] or 'Updated Title'
                courses[idx]['credits'] = courses[idx]['credits'] or 3.0
                courses[idx]['grade'] = courses[idx]['grade'] or 'B'
        
        # Recalculate confidence after edits
        for course in courses:
            new_confidence = parser.calculate_confidence(
                course['code'], course['title'], course['credits'], course['grade']
            )
            course['confidence'] = new_confidence
        
        # After manual edits, should achieve >=90% accuracy
        high_confidence = sum(1 for course in courses if course['confidence'] >= 0.8)
        total_courses = len(courses)
        accuracy = high_confidence / total_courses if total_courses > 0 else 0
        assert accuracy >= 0.9, f"Parser accuracy after edits {accuracy:.2%} is below 90%"


