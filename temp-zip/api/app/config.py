
import os
from typing import Optional


class Settings:
    database_url: str = os.getenv("DATABASE_URL", "postgresql://postgres:postgres@localhost:5432/suny_bridge")
    api_host: str = os.getenv("API_HOST", "0.0.0.0")
    api_port: int = int(os.getenv("API_PORT", "8000"))
    
    # Grade mapping (4.0 scale)
    GRADE_MAP = {
        "A": 4.0, "A-": 3.7, "B+": 3.3, "B": 3.0, "B-": 2.7,
        "C+": 2.3, "C": 2.0, "C-": 1.7, "D+": 1.3, "D": 1.0, "F": 0.0
    }
    
    # Non-GPA grades
    NON_GPA_GRADES = {"P", "NP", "W", "I", "S", "U"}
    
    # Default residency requirement
    DEFAULT_RESIDENCY_CREDITS = 30
    
    # Bucket inference map
    BUCKET_MAP = {
        "math_core": {
            "titles": ["calculus", "algebra", "trigonometry", "precalculus"],
            "codes": ["MAT", "MATH", "AMAT", "MTH"]
        },
        "prog_intro": {
            "titles": ["programming", "computer science", "introduction to programming"],
            "codes": ["CSE", "CS", "CIS", "CINF", "CSCI"]
        },
        "sci_seq": {
            "titles": ["physics", "chemistry", "biology", "general physics", "general chemistry", "general biology"],
            "codes": ["PHY", "PHYS", "CHE", "CHEM", "BIO", "BIOL", "APHY", "ACHA", "ABIO"]
        },
        "eng_comp": {
            "titles": ["english", "composition", "writing", "literature"],
            "codes": ["ENG", "ENGL", "AENG"]
        },
        "business_core": {
            "titles": ["accounting", "management", "economics", "business", "marketing", "finance"],
            "codes": ["ACC", "ACCT", "MGT", "MGMT", "ECO", "ECON", "MGA", "MGG"]
        }
    }
    
    # Prerequisite map
    PREREQ_MAP = {
        "CSE 114": ["CSE 214"],
        "CIS 120": ["CIS 121"],
        "CS 120": ["CS 140"],
        "MAT 125": ["MAT 126"],
        "MATH 224": ["MATH 225"],
        "ENG 101": ["ENG 102"],
        "ECO 110": ["ECO 111"],
        "PHY 131": ["PHY 132"],
        "CHE 131": ["CHE 132"]
    }


settings = Settings()


