
import pytest
from ..services.mapping import map_courses, find_direct_equivalency, check_min_grade
from ..models import School, Course, Equivalency


class TestMapping:
    def test_check_min_grade(self):
        # Test grade comparisons
        assert check_min_grade("A", "C") == True
        assert check_min_grade("B+", "B") == True
        assert check_min_grade("B", "B+") == False
        assert check_min_grade("C", "B") == False
        assert check_min_grade("A-", "A") == False
        assert check_min_grade("A", "A-") == True
        
        # Test edge cases
        assert check_min_grade(None, "C") == True
        assert check_min_grade("A", None) == True
        assert check_min_grade(None, None) == True

    def test_find_direct_equivalency(self, seeded_session):
        """Test finding direct equivalencies."""
        # Test FSC to SBU mapping
        from sqlmodel import select
        fsc_school = seeded_session.exec(select(School).where(School.key == "FSC")).first()
        sbu_school = seeded_session.exec(select(School).where(School.key == "SBU")).first()
        
        assert fsc_school is not None
        assert sbu_school is not None
        
        # Test known equivalency: FSC CIS 120 -> SBU CSE 114
        result = find_direct_equivalency(seeded_session, fsc_school.id, sbu_school.id, "CIS 120")
        
        assert result is not None
        assert result['source_course'].code == "CIS 120"
        assert result['target_course'].code == "CSE 114"
        assert result['equivalency'].min_grade == "C"

    def test_map_courses_direct_equivalency(self, seeded_session):
        """Test mapping courses with direct equivalencies."""
        # Create a mock transcript with known courses
        transcript_id = "test-transcript-123"
        
        # This would normally be done by the parser, but for testing we'll simulate
        # The actual mapping function expects parsed courses in the database
        # For this test, we'll focus on the equivalency logic
        
        # Test that we can find equivalencies for known course pairs
        fsc_school = seeded_session.exec(select(School).where(School.key == "FSC")).first()
        sbu_school = seeded_session.exec(select(School).where(School.key == "SBU")).first()
        
        # Test specific known mappings
        test_cases = [
            ("CIS 120", "CSE 114"),
            ("MAT 125", "MAT 125"),
            ("ENG 101", "ENG 101"),
            ("PHY 131", "PHY 131")
        ]
        
        for source_code, expected_target in test_cases:
            result = find_direct_equivalency(seeded_session, fsc_school.id, sbu_school.id, source_code)
            if result:
                assert result['target_course'].code == expected_target

    def test_map_courses_min_grade_requirements(self, seeded_session):
        """Test that minimum grade requirements are properly checked."""
        fsc_school = seeded_session.exec(select(School).where(School.key == "FSC")).first()
        sbu_school = seeded_session.exec(select(School).where(School.key == "SBU")).first()
        
        # Test with grade that meets requirement
        result = find_direct_equivalency(seeded_session, fsc_school.id, sbu_school.id, "CIS 120")
        if result:
            equivalency = result['equivalency']
            assert equivalency.min_grade == "C"
            
            # Test grade checking
            assert check_min_grade("A", equivalency.min_grade) == True
            assert check_min_grade("B", equivalency.min_grade) == True
            assert check_min_grade("C", equivalency.min_grade) == True
            assert check_min_grade("D", equivalency.min_grade) == False
            assert check_min_grade("F", equivalency.min_grade) == False

    def test_map_courses_no_equivalency(self, seeded_session):
        """Test mapping when no equivalency exists."""
        fsc_school = seeded_session.exec(select(School).where(School.key == "FSC")).first()
        sbu_school = seeded_session.exec(select(School).where(School.key == "SBU")).first()
        
        # Test with a course that has no equivalency
        result = find_direct_equivalency(seeded_session, fsc_school.id, sbu_school.id, "NONEXISTENT 999")
        assert result is None

    def test_map_courses_different_schools(self, seeded_session):
        """Test mapping between different school pairs."""
        # Test FSC to BING
        fsc_school = seeded_session.exec(select(School).where(School.key == "FSC")).first()
        bing_school = seeded_session.exec(select(School).where(School.key == "BING")).first()
        
        result = find_direct_equivalency(seeded_session, fsc_school.id, bing_school.id, "CIS 120")
        if result:
            assert result['target_course'].code == "CS 120"
        
        # Test FSC to UB
        ub_school = seeded_session.exec(select(School).where(School.key == "UB")).first()
        result = find_direct_equivalency(seeded_session, fsc_school.id, ub_school.id, "CIS 120")
        if result:
            assert result['target_course'].code == "CSE 115"
