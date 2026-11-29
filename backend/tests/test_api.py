import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


def test_health():
    r = client.get("/api/v1/health")
    assert r.status_code == 200
    assert r.json()["status"] == "healthy"


def test_prediction():
    payload = {"gre_score": 320, "toefl_score": 110, "university_rating": 4,
               "sop": 4.0, "lor": 4.0, "cgpa": 8.5, "research": 1}
    r = client.post("/api/v1/predictions", json=payload)
    assert r.status_code == 200
    data = r.json()
    assert "admission_probability" in data
    assert "predicted_outcome" in data
    assert "disclaimer" in data


def test_list_models():
    r = client.get("/api/v1/models")
    assert r.status_code == 200
    assert isinstance(r.json(), list)


def test_model_metrics():
    r = client.get("/api/v1/models/metrics")
    assert r.status_code == 200
    assert "xgboost" in r.json()


def test_analytics_overview():
    r = client.get("/api/v1/analytics/overview")
    assert r.status_code == 200
    assert "total_students" in r.json()


def test_create_student():
    payload = {"name": "Test Student", "gre_score": 310, "toefl_score": 105,
               "university_rating": 3, "sop": 3.5, "lor": 3.5, "cgpa": 8.0, "research": 0}
    r = client.post("/api/v1/students", json=payload)
    assert r.status_code == 200
    assert r.json()["name"] == "Test Student"