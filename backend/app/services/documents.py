"""Document upload validation, safe storage and verification bookkeeping.

Authenticity is NOT claimed: verification is a human review workflow performed
by authorised staff. Only file-type/size integrity is checked automatically.
"""
from __future__ import annotations

import hashlib
import os
import uuid
from typing import Any

from fastapi import HTTPException, UploadFile
from sqlalchemy.orm import Session

from app.core.config import resolve_path, settings
from app.models.application import Application, Document

_MAGIC = {
    b"%PDF": ".pdf",
    b"\x89PNG\r\n\x1a\n": ".png",
    b"\xff\xd8\xff": ".jpg",
}


def _safe_name(filename: str) -> str:
    name = os.path.basename(filename.replace("\\", "/")).strip()
    name = "".join(ch for ch in name if ch.isalnum() or ch in ".-_ ")
    return name[:200] or "document"


def validate_upload(filename: str, data: bytes) -> tuple[str, str]:
    if not data:
        raise HTTPException(status_code=400, detail="Uploaded file is empty.")
    if len(data) > settings.MAX_UPLOAD_BYTES:
        raise HTTPException(
            status_code=413,
            detail=f"File exceeds the {settings.MAX_UPLOAD_BYTES // (1024 * 1024)} MB limit.",
        )

    extension = os.path.splitext(_safe_name(filename))[1].lower()
    allowed = [e.lower() for e in settings.ALLOWED_UPLOAD_EXTENSIONS]
    if extension not in allowed:
        raise HTTPException(
            status_code=400,
            detail=f"Unsupported file type '{extension}'. Allowed: {', '.join(allowed)}.",
        )

    detected = next((ext for magic, ext in _MAGIC.items() if data.startswith(magic)), None)
    if detected is None:
        raise HTTPException(status_code=400, detail="File content does not match a permitted format.")
    if detected != extension and not (extension == ".jpeg" and detected == ".jpg"):
        raise HTTPException(status_code=400, detail="File extension does not match its content.")

    return _safe_name(filename), extension


def upload(
    db: Session,
    application: Application,
    user_id: int,
    doc_type: str,
    file: UploadFile,
) -> Document:
    data = file.file.read()
    safe_name, extension = validate_upload(file.filename or "document", data)
    digest = hashlib.sha256(data).hexdigest()

    duplicate = (
        db.query(Document)
        .filter(Document.application_id == application.id)
        .filter(Document.sha256 == digest)
        .filter(Document.doc_type == doc_type)
        .first()
    )
    if duplicate:
        raise HTTPException(status_code=409, detail="This document was already uploaded for this application.")

    directory = os.path.join(resolve_path(settings.UPLOAD_DIR), str(application.id))
    os.makedirs(directory, exist_ok=True)
    stored_name = f"{uuid.uuid4().hex}{extension}"
    full_path = os.path.join(directory, stored_name)
    with open(full_path, "wb") as handle:
        handle.write(data)
        os.fsync(handle.fileno())

    document = Document(
        application_id=application.id,
        doc_type=doc_type,
        original_filename=safe_name,
        stored_filename=stored_name,
        content_type=file.content_type,
        size_bytes=len(data),
        sha256=digest,
        status="Pending",
        uploaded_by=user_id,
    )
    db.add(document)

    application.required_documents = list(settings.REQUIRED_DOCUMENTS)
    db.flush()
    update_verification_flag(db, application)
    return document


def update_verification_flag(db: Session, application: Application) -> bool:
    """Recompute the all-required-documents-verified flag from stored rows."""
    rows = db.query(Document).filter(Document.application_id == application.id).all()
    application.documents_verified = all(
        any(row.doc_type == kind and row.status == "Verified" for row in rows)
        for kind in settings.REQUIRED_DOCUMENTS
    )
    db.flush()
    return bool(application.documents_verified)


def document_path(document: Document) -> str:
    base = os.path.abspath(resolve_path(settings.UPLOAD_DIR))
    full = os.path.abspath(os.path.join(base, str(document.application_id), document.stored_filename))
    if os.path.commonpath([base, full]) != base:
        raise HTTPException(status_code=400, detail="Invalid document path.")
    return full


def to_dict(document: Document) -> dict[str, Any]:
    return {
        "id": document.id,
        "application_id": document.application_id,
        "doc_type": document.doc_type,
        "original_filename": document.original_filename,
        "size_bytes": document.size_bytes,
        "content_type": document.content_type,
        "sha256": document.sha256,
        "status": document.status,
        "uploaded_at": document.uploaded_at.isoformat() if document.uploaded_at else None,
        "reviewed_by": document.reviewed_by,
        "reviewed_at": document.reviewed_at.isoformat() if document.reviewed_at else None,
        "review_notes": document.review_notes,
    }
