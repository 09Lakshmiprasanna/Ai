from conftest import token, valid_application

PDF = b"%PDF-1.4\n1 0 obj\n<<>>\nendobj\n%%EOF"
PNG = b"\x89PNG\r\n\x1a\n" + b"\x00" * 32


def _created(client, program, username="student", password="StudentPass123"):
    headers = token(client, username, password)
    response = client.post("/api/v1/applications", json=valid_application(program.id), headers=headers)
    assert response.status_code == 201
    return response.json(), headers


def test_document_upload_validation_and_duplicates(client, users, program):
    application, student = _created(client, program)
    app_id = application["id"]

    bad_ext = client.post(
        f"/api/v1/applications/{app_id}/documents",
        data={"doc_type": "transcript"},
        files={"file": ("notes.exe", PDF, "application/octet-stream")},
        headers=student,
    )
    assert bad_ext.status_code == 400

    bad_magic = client.post(
        f"/api/v1/applications/{app_id}/documents",
        data={"doc_type": "transcript"},
        files={"file": ("fake.pdf", PNG, "application/pdf")},
        headers=student,
    )
    assert bad_magic.status_code == 400

    first = client.post(
        f"/api/v1/applications/{app_id}/documents",
        data={"doc_type": "transcript"},
        files={"file": ("transcript.pdf", PDF, "application/pdf")},
        headers=student,
    )
    assert first.status_code == 201, first.text
    assert first.json()["status"] == "Pending"

    duplicate = client.post(
        f"/api/v1/applications/{app_id}/documents",
        data={"doc_type": "transcript"},
        files={"file": ("copy.pdf", PDF, "application/pdf")},
        headers=student,
    )
    assert duplicate.status_code == 409


def test_verification_workflow_and_access(client, users, program):
    application, student = _created(client, program)
    app_id = application["id"]
    admin = token(client, "admin", "AdminPass123")

    upload = client.post(
        f"/api/v1/applications/{app_id}/documents",
        data={"doc_type": "degree_certificate"},
        files={"file": ("degree.pdf", PDF, "application/pdf")},
        headers=student,
    )
    assert upload.status_code == 201
    document_id = upload.json()["id"]

    denied = client.put(
        f"/api/v1/applications/documents/{document_id}/verify",
        data={"decision": "Verified"},
        headers=student,
    )
    assert denied.status_code == 403

    verified = client.put(
        f"/api/v1/applications/documents/{document_id}/verify",
        data={"decision": "Verified", "notes": "Checked against original"},
        headers=admin,
    )
    assert verified.status_code == 200
    assert verified.json()["reviewed_by"] == "admin"

    requirements = client.get(f"/api/v1/applications/{app_id}/documents/requirements", headers=student).json()
    assert "transcript" in requirements["missing"]
    assert requirements["all_verified"] is False
    assert "human" in requirements["note"].lower()

    other = token(client, "other", "OtherPass123")
    assert client.get(f"/api/v1/applications/documents/{document_id}/download", headers=other).status_code == 404
    assert client.get(f"/api/v1/applications/documents/{document_id}/download", headers=student).status_code == 200

    admin_notifications = client.get("/api/v1/notifications", headers=admin).json()
    assert any(item["type"] == "document.uploaded" for item in admin_notifications)


def test_upload_size_limit(client, users, program, monkeypatch):
    from app.core.config import settings

    monkeypatch.setattr(settings, "MAX_UPLOAD_BYTES", 16)
    application, student = _created(client, program)
    response = client.post(
        f"/api/v1/applications/{application['id']}/documents",
        data={"doc_type": "identity_proof"},
        files={"file": ("id.pdf", PDF, "application/pdf")},
        headers=student,
    )
    assert response.status_code == 413
