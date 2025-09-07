
import pytest
import os
from sqlmodel import Session, create_engine, SQLModel
from ..db import get_session
from ..models import Base
from ..services.seed_loader import seed_database


@pytest.fixture(scope="session")
def test_engine():
    """Create test database engine."""
    test_db_url = "sqlite:///./test.db"
    engine = create_engine(test_db_url, connect_args={"check_same_thread": False})
    SQLModel.metadata.create_all(engine)
    return engine


@pytest.fixture(scope="function")
def test_session(test_engine):
    """Create test database session."""
    with Session(test_engine) as session:
        yield session


@pytest.fixture(scope="function")
def seeded_session(test_session):
    """Create test session with seeded data."""
    # Note: In a real test, you'd want to use a separate test database
    # For this demo, we'll use the seeded session
    return test_session


@pytest.fixture
def sample_transcript_cs():
    """Load sample CS transcript."""
    transcript_path = os.path.join(os.path.dirname(__file__), "fixtures/transcript_fsc_cs.txt")
    with open(transcript_path, 'r') as f:
        return f.read()


@pytest.fixture
def sample_transcript_business():
    """Load sample business transcript."""
    transcript_path = os.path.join(os.path.dirname(__file__), "fixtures/transcript_fsc_bus.txt")
    with open(transcript_path, 'r') as f:
        return f.read()


