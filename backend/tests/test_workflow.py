import pytest
from starlette.websockets import WebSocketDisconnect

from conftest import token, valid_application


def _submit(client, headers, program_id, **overrides):
    payload = valid_application(program_id)
    payload.update(overrides)
    return client.post("/api/v1/applications", json=payload, headers=headers)


def test_student_registration_cannot_request_admin_role(client):
    response = client.post(
        "/api/v1/auth/register",
        json={"username": "newuser", "email": "new@test.local", "password": "StrongPass123", "role": "admin"},
    )
    assert response.status_code == 201
    assert response.json()["role"] == "student"


def test_weak_password_rejected(client):
    response = client.post(
        "/api/v1/auth/register",
        json={"username": "weak", "email": "weak@test.local", "password": "short"},
    )
    assert response.status_code == 422


def test_student_cannot_approve_application(client, users, program):
    student = token(client, "student", "StudentPass123")
    created = _submit(client, student, program.id)
    assert created.status_code == 201
    app_id = created.json()["id"]

    denied = client.put(
        f"/api/v1/applications/{app_id}/status",
        json={"new_status": "Approved"},
        headers=student,
    )
    assert denied.status_code == 403


def test_student_data_isolation(client, users, program):
    owner = token(client, "student", "StudentPass123")
    other = token(client, "other", "OtherPass123")
    created = _submit(client, owner, program.id)
    app_id = created.json()["id"]

    assert client.get(f"/api/v1/applications/{app_id}", headers=other).status_code == 404
    assert all(item["user_id"] is not None for item in client.get("/api/v1/applications", headers=other).json())
    assert len(client.get("/api/v1/applications", headers=other).json()) == 0


def test_duplicate_submission_blocked(client, users, program):
    student = token(client, "student", "StudentPass123")
    assert _submit(client, student, program.id).status_code == 201
    duplicate = _submit(client, student, program.id)
    assert duplicate.status_code == 409


def test_mandatory_fields_rejected(client, users, program):
    student = token(client, "student", "StudentPass123")
    payload = valid_application(program.id)
    payload.pop("cgpa")
    response = client.post("/api/v1/applications", json=payload, headers=student)
    assert response.status_code == 422
    assert "cgpa" in str(response.json()["detail"])


def test_eligibility_recalculates_after_academic_change(client, users, program):
    student = token(client, "student", "StudentPass123")
    created = _submit(client, student, program.id)
    assert created.json()["eligibility"] == "Eligible"
    app_id = created.json()["id"]

    updated = client.put(
        f"/api/v1/applications/{app_id}/academics",
        json={"cgpa": 6.0},
        headers=student,
    )
    assert updated.status_code == 200
    assert updated.json()["eligibility"] == "Not Eligible"

    details = client.get(f"/api/v1/applications/{app_id}/eligibility", headers=student).json()
    assert details["eligible"] is False
    assert any(check["criterion"] == "cgpa" and not check["passed"] for check in details["checks"])
    assert details["criteria_source"] == f"program:{program.code}"


def test_prediction_is_real_versioned_and_explained(client, users, program):
    student = token(client, "student", "StudentPass123")
    created = _submit(client, student, program.id)
    data = created.json()
    assert 0.0 <= data["admission_probability"] <= 1.0
    assert data["prediction_version"].startswith("linear_regression@")
    assert data["predicted_at"] is not None
    assert data["prediction_category"] in {"Low", "Moderate", "High", "Very High"}

    prediction = client.get(f"/api/v1/applications/{data['id']}/prediction", headers=student).json()
    assert prediction["confidence"]["level"] == 0.8
    assert len(prediction["confidence"]["interval"]) == 2
    assert prediction["contributions"]
    assert prediction["additivity_verified"] is True
    assert "not a guarantee" in prediction["disclaimer"].lower()


def test_prediction_refuses_fabricated_inputs(client, users):
    student = token(client, "student", "StudentPass123")
    response = client.post("/api/v1/predictions", json={"cgpa": 8.0}, headers=student)
    assert response.status_code == 422


def test_status_transitions_and_notifications(client, users, program):
    admin = token(client, "admin", "AdminPass123")
    student = token(client, "student", "StudentPass123")
    created = _submit(client, student, program.id)
    app_id = created.json()["id"]

    invalid = client.put(
        f"/api/v1/applications/{app_id}/status",
        json={"new_status": "Approved"},
        headers=admin,
    )
    assert invalid.status_code == 409

    for status in ("Under Review", "Eligible", "Shortlisted", "Approved"):
        response = client.put(
            f"/api/v1/applications/{app_id}/status",
            json={"new_status": status},
            headers=admin,
        )
        assert response.status_code == 200, response.text

    history = client.get(f"/api/v1/applications/{app_id}/history", headers=student).json()
    assert [item["new_status"] for item in history][-4:] == [
        "Under Review",
        "Eligible",
        "Shortlisted",
        "Approved",
    ]
    notifications = client.get("/api/v1/notifications", headers=student).json()
    assert any(item["type"] == "application.status_changed" for item in notifications)


def test_merit_ranking_transparent_and_deterministic(client, users, program):
    student = token(client, "student", "StudentPass123")
    created = _submit(client, student, program.id)
    admin = token(client, "admin", "AdminPass123")

    ranking = client.get("/api/v1/admin/merit/Testing", headers=admin).json()
    assert ranking["ranking"][0]["application_code"] == created.json()["application_code"]
    explanation = ranking["ranking"][0]["explanation"]
    assert explanation["components"]["cgpa"]["weight"] == 0.4
    assert "ML admission probability is not part of the merit score." in explanation["excludes"]
    assert client.get("/api/v1/admin/merit/Testing/history", headers=admin).status_code == 200


def test_profile_and_recommendations_use_real_data(client, users, program):
    student = token(client, "student", "StudentPass123")
    created = _submit(client, student, program.id)
    app_id = created.json()["id"]

    profile = client.get(f"/api/v1/applications/{app_id}/profile", headers=student).json()
    assert profile["subject_analysis"]["subjects"][0]["subject"] == "Mathematics"
    assert profile["percentiles"]["cgpa"]["value"] == 8.5
    assert profile["prediction"]["model_version"] == created.json()["prediction_version"]

    recommendations = client.get(f"/api/v1/applications/{app_id}/recommendations", headers=student).json()
    assert recommendations["recommended"][0]["code"] == "TEST-CS"
    assert recommendations["method"]["weights"]["subject_fit"] == 0.45


def test_dashboard_reflects_database(client, users, program):
    student = token(client, "student", "StudentPass123")
    admin = token(client, "admin", "AdminPass123")
    _submit(client, student, program.id)

    stats = client.get("/api/v1/admin/dashboard", headers=admin).json()
    assert stats["total_applications"] == 1
    assert stats["by_status"]["Submitted"] == 1
    assert stats["by_department"]["Testing"] == 1
    assert stats["prediction_distribution"]["High"] == 1

    assert client.get("/api/v1/admin/dashboard", headers=student).status_code == 403


def test_forecast_reports_insufficient_data(client, users, program):
    admin = token(client, "admin", "AdminPass123")
    result = client.get("/api/v1/admin/forecast", headers=admin).json()
    assert result["departments"][0]["status"] == "insufficient_data"
    assert result["departments"][0]["forecast"] is None


def test_audit_log_records_actions(client, users, program):
    student = token(client, "student", "StudentPass123")
    admin = token(client, "admin", "AdminPass123")
    created = _submit(client, student, program.id)
    client.put(
        f"/api/v1/applications/{created.json()['id']}/status",
        json={"new_status": "Under Review"},
        headers=admin,
    )
    actions = [item["action"] for item in client.get("/api/v1/admin/audit", headers=admin).json()]
    assert "application.create" in actions
    assert "application.status_change" in actions


def test_websocket_requires_valid_token(client, users):
    with pytest.raises(WebSocketDisconnect):
        with client.websocket_connect("/api/v1/ws?token=invalid"):
            pass


def test_websocket_accepts_valid_token(client, users):
    student = token(client, "student", "StudentPass123")
    with client.websocket_connect(f"/api/v1/ws?token={student['Authorization'].split()[1]}") as websocket:
        message = websocket.receive_json()
    assert message["type"] == "connected"
    assert "user:" in message["channels"][0]
