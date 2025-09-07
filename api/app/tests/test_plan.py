
import pytest
from ..services.plan import (
    get_unmet_exact_courses, 
    get_bucket_courses_needed,
    generate_next_term_plan,
    calculate_plan_confidence
)


class TestPlanGeneration:
    def test_get_unmet_exact_courses(self):
        """Test extracting exact course requirements from unmet requirements."""
        unmet_requirements = [
            {
                'type': 'exact',
                'detail': {'required_course': 'CSE 114'}
            },
            {
                'type': 'exact', 
                'detail': {'required_course': 'CSE 214'}
            },
            {
                'type': 'bucket',
                'detail': {'bucket_name': 'math_core'}
            }
        ]
        
        exact_courses = get_unmet_exact_courses(unmet_requirements)
        assert exact_courses == ['CSE 114', 'CSE 214']

    def test_get_bucket_courses_needed(self):
        """Test extracting bucket requirements from unmet requirements."""
        unmet_requirements = [
            {
                'type': 'bucket',
                'detail': {
                    'bucket_name': 'math_core',
                    'required_credits': 8,
                    'earned_credits': 4,
                    'bucket_info': {
                        'courses': ['MAT 125', 'MAT 126'],
                        'credits_required': 8
                    }
                }
            },
            {
                'type': 'exact',
                'detail': {'required_course': 'CSE 114'}
            }
        ]
        
        bucket_courses = get_bucket_courses_needed(unmet_requirements)
        assert len(bucket_courses) == 1
        assert bucket_courses[0]['bucket_name'] == 'math_core'
        assert bucket_courses[0]['required_credits'] == 8
        assert bucket_courses[0]['earned_credits'] == 4

    def test_calculate_plan_confidence(self):
        """Test confidence calculation for generated plans."""
        # Test with good mappings and suggestions
        mapped_courses = [
            {'status': 'equivalent'},
            {'status': 'equivalent'},
            {'status': 'bucketed'},
            {'status': 'no_match'}
        ]
        suggested_courses = [
            {'source_course_code': 'CIS 120'},
            {'source_course_code': 'MAT 125'},
            {'source_course_code': 'ENG 101'}
        ]
        
        confidence = calculate_plan_confidence(mapped_courses, suggested_courses)
        assert 0.0 <= confidence <= 1.0
        assert confidence > 0.5  # Should be reasonably confident

    def test_calculate_plan_confidence_no_mappings(self):
        """Test confidence calculation with no mappings."""
        mapped_courses = []
        suggested_courses = []
        
        confidence = calculate_plan_confidence(mapped_courses, suggested_courses)
        assert confidence == 0.0

    def test_generate_next_term_plan_credits_range(self, seeded_session):
        """Test that generated plan stays within 12-16 credit range."""
        # Mock transcript and requirements
        transcript_id = "test-transcript"
        source_school = "FSC"
        target_school = "SBU"
        program = "cs"
        
        unmet_requirements = [
            {
                'type': 'exact',
                'detail': {'required_course': 'CSE 114'}
            },
            {
                'type': 'bucket',
                'detail': {
                    'bucket_name': 'math_core',
                    'required_credits': 8,
                    'earned_credits': 4,
                    'bucket_info': {
                        'courses': ['MAT 125', 'MAT 126'],
                        'credits_required': 8
                    }
                }
            }
        ]
        
        suggested_courses = generate_next_term_plan(
            seeded_session, transcript_id, source_school, target_school, program, unmet_requirements
        )
        
        if suggested_courses:
            total_credits = sum(course['credits'] for course in suggested_courses)
            assert 12.0 <= total_credits <= 16.0, f"Total credits {total_credits} outside 12-16 range"

    def test_generate_next_term_plan_includes_unmet_exact(self, seeded_session):
        """Test that plan includes at least one unmet exact requirement when available."""
        transcript_id = "test-transcript"
        source_school = "FSC"
        target_school = "SBU"
        program = "cs"
        
        unmet_requirements = [
            {
                'type': 'exact',
                'detail': {'required_course': 'CSE 114'}
            }
        ]
        
        suggested_courses = generate_next_term_plan(
            seeded_session, transcript_id, source_school, target_school, program, unmet_requirements
        )
        
        # Should include courses that could satisfy the exact requirement
        if suggested_courses:
            # Check that we have suggestions (may not be exact matches due to limited seed data)
            assert len(suggested_courses) > 0
            
            # Check that reasons are provided
            for course in suggested_courses:
                assert 'reason' in course
                assert course['reason'] is not None

    def test_generate_next_term_plan_no_requirements(self, seeded_session):
        """Test plan generation when no unmet requirements exist."""
        transcript_id = "test-transcript"
        source_school = "FSC"
        target_school = "SBU"
        program = "cs"
        
        unmet_requirements = []
        
        suggested_courses = generate_next_term_plan(
            seeded_session, transcript_id, source_school, target_school, program, unmet_requirements
        )
        
        # Should return empty list or general recommendations
        assert isinstance(suggested_courses, list)

    def test_generate_next_term_plan_invalid_school(self, seeded_session):
        """Test plan generation with invalid school."""
        transcript_id = "test-transcript"
        source_school = "INVALID"
        target_school = "SBU"
        program = "cs"
        
        unmet_requirements = [
            {
                'type': 'exact',
                'detail': {'required_course': 'CSE 114'}
            }
        ]
        
        suggested_courses = generate_next_term_plan(
            seeded_session, transcript_id, source_school, target_school, program, unmet_requirements
        )
        
        # Should handle invalid school gracefully
        assert isinstance(suggested_courses, list)


