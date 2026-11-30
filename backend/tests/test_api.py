import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from fastapi.testclient import TestClient
from app.main import app
from app.db.database import SessionLocal
from app.models.user import User
from app.core.security import hash_password

client = TestClient(app)


def get_token():
    db = SessionLocal()
    if not db.query(User).filter(User.username == "testuser").first():
        db.add(User(username="testuser", email="test@test.com", hashed_password=hash_password("testpass"), role="admin"))
        db.commit()
    db.close()
    r = client.post("/api/v1/auth/login", json={"username": "testuser", "password": "testpass"})
    return r.json()["access_token"]


def auth_headers():
    return {"Authorization": f"Bearer {get_token()}"}


def test_health():
    r = client.get("/api/v1/health")
    assert r.status_code == 200


def test_unauth_prediction():
    r = client.post("/api/v1/predictions", json={"gre_score": 320, "toefl_score": 110, "university_rating": 4, "sop": 4.0, "lor": 4.0, "cgpa": 8.5, "research": 1})
    assert r.status_code == 401


def test_auth_prediction():
    r = client.post("/api/v1/predictions", json={"gre_score": 320, "toefl_score": 110, "university_rating": 4, "sop": 4.0, "lor": 4.0, "cgpa": 8.5, "research": 1}, headers=auth_headers())
    assert r.status_code == 200
    assert "admission_probability" in r.json()


def test_list_models():
    assert client.get("/api/v1/models").status_code == 401
    r = client.get("/api/v1/models", headers=auth_headers())
    assert r.status_code == 200


def test_model_metrics():
    assert client.get("/api/v1/models/metrics").status_code == 401
    r = client.get("/api/v1/models/metrics", headers=auth_headers())
    assert r.status_code == 200


def test_analytics_overview():
    r = client.get("/api/v1/analytics/overview", headers=auth_headers())
    assert r.status_code == 200


def test_create_student():
    r = client.post("/api/v1/students", json={"name": "Test Student", "gre_score": 310, "toefl_score": 105, "university_rating": 3, "sop": 3.5, "lor": 3.5, "cgpa": 8.0, "research": 0}, headers=auth_headers())
    assert r.status_code in (200, 201)


def test_invalid_token():
    r = client.post("/api/v1/predictions", json={"gre_score": 320, "toefl_score": 110, "university_rating": 4, "sop": 4.0, "lor": 4.0, "cgpa": 8.5, "research": 1}, headers={"Authorization": "Bearer invalid"})
    assert r.status_code == 401