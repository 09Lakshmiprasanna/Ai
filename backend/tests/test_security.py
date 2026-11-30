from conftest import token, valid_application
from app.core.limiter import limiter


def test_health_reports_model_and_secret_warning(client):
    response = client.get("/api/v1/health").json()
    assert response["status"] == "healthy"
    assert "admission" in response["models"]
    assert "security_warning" in response


def test_protected_endpoints_require_authentication(client):
    for path in (
        "/api/v1/applications",
        "/api/v1/programs",
        "/api/v1/notifications",
        "/api/v1/predictions",
        "/api/v1/models",
    ):
        assert client.get(path).status_code == 401, path
    assert client.get("/api/v1/admin/dashboard").status_code == 401
    assert client.get("/api/v1/analytics/overview").status_code == 401


def test_student_cannot_access_admin_endpoints(client, users, program):
    student = token(client, "student", "StudentPass123")
    for path in (
        "/api/v1/admin/dashboard",
        "/api/v1/admin/audit",
        "/api/v1/admin/forecast",
        "/api/v1/analytics/overview",
    ):
        assert client.get(path, headers=student).status_code == 403, path


def test_query_parameters_do_not_allow_sql_injection(client, users, program):
    student = token(client, "student", "StudentPass123")
    response = client.get("/api/v1/applications", params={"status": "' OR 1=1 --"}, headers=student)
    assert response.status_code == 200
    assert response.json() == []


def test_login_rate_limiting(client, users):
    previous = limiter.enabled
    limiter.enabled = True
    try:
        codes = [
            client.post(
                "/api/v1/auth/login",
                json={"username": "student", "password": "wrong-password"},
            ).status_code
            for _ in range(15)
        ]
        assert 429 in codes
    finally:
        limiter.enabled = previous


def test_unhandled_errors_do_not_leak_details(client, users, monkeypatch):
    from app.api.v1 import admin as admin_api

    def explode(*args, **kwargs):
        raise RuntimeError("database password is secret")

    from fastapi.testclient import TestClient
    from app.main import app

    monkeypatch.setattr(admin_api.dashboard_service, "dashboard", explode)
    admin = token(client, "admin", "AdminPass123")
    with TestClient(app, raise_server_exceptions=False) as quiet_client:
        response = quiet_client.get("/api/v1/admin/dashboard", headers=admin)
    assert response.status_code == 500
    assert response.json()["detail"] == "Internal server error"
    assert "secret" not in response.text
