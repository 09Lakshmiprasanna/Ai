import os
from datetime import datetime, timezone

from fastapi import APIRouter, Depends, File, Form, HTTPException, Request, UploadFile
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session

from app.core.auth import assert_can_view, get_current_user, is_staff, require_staff
from app.core.config import settings
from app.core.limiter import limiter
from app.db.database import get_db
from app.models.application import Application, Document
from app.services import audit, documents as document_service, notifications
from app.services.realtime import manager

router = APIRouter()


def _application(db: Session, app_id: int, user) -> Application:
    application = db.query(Application).filter(Application.id == app_id).first()
    if not application:
        raise HTTPException(status_code=404, detail="Application not found")
    assert_can_view(user, application.user_id)
    return application


@router.get("/{app_id}/documents/requirements")
def requirements(app_id: int, db: Session = Depends(get_db), user=Depends(get_current_user)):
    application = _application(db, app_id, user)
    rows = db.query(Document).filter(Document.application_id == app_id).all()
    return {
        "required": list(settings.REQUIRED_DOCUMENTS),
        "submitted": [
            {
                "doc_type": row.doc_type,
                "status": row.status,
                "original_filename": row.original_filename,
            }
            for row in rows
        ],
        "missing": [
            kind for kind in settings.REQUIRED_DOCUMENTS
            if not any(row.doc_type == kind for row in rows)
        ],
        "all_verified": bool(application.documents_verified),
        "note": "Verification is performed by a human reviewer (authorised staff); file-type checks are automatic only.",
    }


@router.get("/{app_id}/documents")
def list_documents(app_id: int, db: Session = Depends(get_db), user=Depends(get_current_user)):
    _application(db, app_id, user)
    rows = db.query(Document).filter(Document.application_id == app_id).all()
    return [document_service.to_dict(row) for row in rows]


@router.post("/{app_id}/documents", status_code=201)
@limiter.limit(settings.RATE_LIMIT_UPLOAD)
async def upload_document(
    request: Request,
    app_id: int,
    doc_type: str = Form(...),
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    user=Depends(get_current_user),
):
    application = _application(db, app_id, user)
    if doc_type not in settings.REQUIRED_DOCUMENTS:
        raise HTTPException(
            status_code=400,
            detail=f"doc_type must be one of {settings.REQUIRED_DOCUMENTS}",
        )
    if application.status in {"Approved", "Rejected"}:
        raise HTTPException(status_code=409, detail="Finalised applications cannot accept documents.")

    document = document_service.upload(db, application, user.id, doc_type, file)
    audit.log(
        db,
        "document.upload",
        "document",
        document.id,
        {"doc_type": doc_type, "sha256": document.sha256},
        actor=user,
        request=request,
    )
    db.commit()

    await notifications.notify_admins(
        db,
        application.id,
        "document.uploaded",
        "Document uploaded for review",
        f"{doc_type} uploaded for {application.application_code}.",
        application.application_code,
    )
    await manager.publish(
        {"type": "dashboard.refresh", "application_id": application.id},
        ["role:admin"],
    )
    db.commit()
    return document_service.to_dict(document)


@router.put("/documents/{document_id}/verify")
async def verify_document(
    request: Request,
    document_id: int,
    decision: str = Form(...),
    notes: str | None = Form(default=None),
    db: Session = Depends(get_db),
    user=Depends(require_staff),
):
    if decision not in {"Verified", "Rejected"}:
        raise HTTPException(status_code=400, detail="decision must be 'Verified' or 'Rejected'")
    document = db.query(Document).filter(Document.id == document_id).first()
    if not document:
        raise HTTPException(status_code=404, detail="Document not found")
    application = db.query(Application).filter(Application.id == document.application_id).first()

    document.status = decision
    document.reviewed_by = user.username
    document.reviewed_at = datetime.now(timezone.utc)
    document.review_notes = notes
    document_service.update_verification_flag(db, application)

    audit.log(
        db,
        "document.verify",
        "document",
        document.id,
        {"decision": decision, "application_code": application.application_code},
        actor=user,
        request=request,
    )
    db.commit()

    await notifications.notify_user(
        db,
        application.user_id,
        application.id,
        "document.verified" if decision == "Verified" else "document.rejected",
        f"Document {decision.lower()}",
        f"Your {document.doc_type} for {application.application_code} was {decision.lower()}.",
    )
    db.commit()
    return document_service.to_dict(document)


@router.get("/documents/{document_id}/download")
def download_document(
    document_id: int,
    db: Session = Depends(get_db),
    user=Depends(get_current_user),
):
    document = db.query(Document).filter(Document.id == document_id).first()
    if not document:
        raise HTTPException(status_code=404, detail="Document not found")
    application = db.query(Application).filter(Application.id == document.application_id).first()
    assert_can_view(user, application.user_id)
    path = document_service.document_path(document)
    if not os.path.exists(path):
        raise HTTPException(status_code=404, detail="Stored file is missing")
    return FileResponse(path, filename=document.original_filename, media_type=document.content_type)
