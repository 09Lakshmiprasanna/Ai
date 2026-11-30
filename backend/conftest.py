import os
import sys

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

BACKEND_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.dirname(BACKEND_DIR)
for path in (BACKEND_DIR, PROJECT_ROOT):
    if path not in sys.path:
        sys.path.insert(0, path)

from app.core.limiter import limiter
from app.core.security import hash_password
from app.db.database import Base, get_db
from app.main import app
from app.models import Application, AuditLog, Document, Notification, Prediction, Program, Student, User  # noqa: F401


@pytest.fixture(autouse=True)
def disable_rate_limits():
    """Tests exercise behaviour, not the shared per-IP throttling window."""
    previous = limiter.enabled
    limiter.enabled = False
    yield
    limiter.enabled = previous


@pytest.fixture
def db_session():
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(bind=engine)
    Session = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    session = Session()

    def override_get_db():
        try:
            yield session
        finally:
            pass

    app.dependency_overrides[get_db] = override_get_db
    try:
        yield session
    finally:
        app.dependency_overrides.clear()
        session.close()
        engine.dispose()


@pytest.fixture
def client(db_session):
    with TestClient(app) as test_client:
        yield test_client


@pytest.fixture
def users(db_session):
    admin = User(username="admin", email="admin@test.local", hashed_password=hash_password("AdminPass123"), role="admin")
    student = User(username="student", email="student@test.local", hashed_password=hash_password("StudentPass123"), role="student")
    other = User(username="other", email="other@test.local", hashed_password=hash_password("OtherPass123"), role="student")
    db_session.add_all([admin, student, other])
    db_session.commit()
    return {"admin": admin, "student": student, "other": other}


@pytest.fixture
def program(db_session):
    item = Program(
        code="TEST-CS",
        name="Test Computer Science",
        department="Testing",
        min_cgpa=7.5,
        min_gre=300,
        min_toefl=90,
        min_sop=3.0,
        min_lor=3.0,
        required_subjects=[{"subject": "Mathematics", "min_score": 60}],
        preferred_subjects=[{"subject": "Mathematics", "weight": 1.0}],
        seats=10,
    )
    db_session.add(item)
    db_session.commit()
    return item


def token(client, username: str, password: str) -> dict:
    response = client.post("/api/v1/auth/login", json={"username": username, "password": password})
    assert response.status_code == 200, response.text
    return {"Authorization": f"Bearer {response.json()['access_token']}"}


def valid_application(program_id: int) -> dict:
    return {
        "applicant_name": "Test Applicant",
        "program_id": program_id,
        "academic_year": "2026-27",
        "gre_score": 320,
        "toefl_score": 110,
        "cgpa": 8.5,
        "university_rating": 4,
        "sop": 4.0,
        "lor": 4.0,
        "research": 1,
        "subject_scores": {"Mathematics": 85},
    }
