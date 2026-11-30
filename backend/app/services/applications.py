"""Core admission workflow: validation, IDs, status transitions, recalculation."""
from __future__ import annotations

from datetime import datetime, timezone
from typing import Any

from fastapi import HTTPException
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.config import settings
from app.models.application import Application, ApplicationStatusHistory
from app.models.program import Program
from app.models.user import User
from app.services import audit, eligibility as eligibility_service, merit as merit_service
from app.services import ml_service, notifications
from app.services.realtime import manager

VALID_STATUSES = [
    "Draft",
    "Submitted",
    "Under Review",
    "Documents Pending",
    "Eligible",
    "Not Eligible",
    "Shortlisted",
    "Approved",
    "Rejected",
]

TRANSITIONS: dict[str, set[str]] = {
    "Draft": {"Submitted"},
    "Submitted": {"Under Review", "Documents Pending", "Eligible", "Not Eligible", "Rejected"},
    "Under Review": {"Documents Pending", "Eligible", "Not Eligible", "Shortlisted", "Rejected"},
    "Documents Pending": {"Under Review", "Eligible", "Rejected"},
    "Eligible": {"Shortlisted", "Rejected", "Approved"},
    "Not Eligible": {"Rejected"},
    "Shortlisted": {"Approved", "Rejected"},
    "Approved": set(),
    "Rejected": set(),
}

TERMINAL_STATUSES = {"Approved", "Rejected"}


def _academic_year() -> str:
    now = datetime.now(timezone.utc)
    return f"{now.year}-{str(now.year + 1)[-2:]}"


def generate_application_code(db: Session, academic_year: str) -> str:
    prefix = f"ADM-{academic_year}-"
    last = (
        db.query(Application.application_code)
        .filter(Application.application_code.like(prefix + "%"))
        .order_by(Application.application_code.desc())
        .first()
    )
    next_number = 1
    if last and last[0]:
        try:
            next_number = int(last[0].rsplit("-", 1)[-1]) + 1
        except ValueError:
            next_number = db.query(Application).count() + 1

    for _ in range(100):
        candidate = f"{prefix}{next_number:05d}"
        if not db.query(Application.id).filter(Application.application_code == candidate).first():
            return candidate
        next_number += 1
    raise HTTPException(status_code=503, detail="Could not allocate an application ID.")


def _program_for(db: Session, program_id: int | None) -> Program | None:
    if program_id is None:
        return None
    program = db.query(Program).filter(Program.id == program_id).first()
    if not program:
        raise HTTPException(status_code=404, detail="Programme not found")
    return program


def recalculate(db: Session, application: Application, program: Program | None, actor: User | None = None) -> dict[str, Any]:
    """Recompute eligibility, advisory prediction and merit from current data."""
    eligibility = eligibility_service.evaluate(application, program)
    application.eligibility = eligibility["status"]
    application.eligibility_reason = eligibility["summary"]
    application.eligibility_details = eligibility

    ml_service.apply_to_application(application)

    merit_result = merit_service.compute_merit(application)
    application.merit_score = merit_result["merit_score"]
    application.merit_explanation = merit_result["explanation"]

    application.version = (application.version or 1) + 1
    db.flush()

    return {
        "eligibility": eligibility,
        "merit_score": application.merit_score,
        "probability": application.admission_probability,
    }


async def create(
    db: Session,
    payload: dict[str, Any],
    user: User,
    submit: bool = True,
    request: Any = None,
) -> Application:
    program = _program_for(db, payload.get("program_id"))
    academic_year = payload.get("academic_year") or _academic_year()

    duplicate = (
        db.query(Application)
        .filter(Application.user_id == user.id)
        .filter(Application.program_id == payload.get("program_id"))
        .filter(Application.academic_year == academic_year)
        .first()
    )
    if duplicate:
        raise HTTPException(
            status_code=409,
            detail=f"An application already exists for this programme and year ({duplicate.application_code}).",
        )

    data = {k: v for k, v in payload.items() if k not in {"id", "submit"}}
    application = Application(**data)
    application.user_id = user.id
    application.academic_year = academic_year
    application.department = program.department if program else payload.get("department") or "General"
    application.application_code = generate_application_code(db, academic_year)
    application.status = "Submitted" if submit else "Draft"
    application.submitted_at = datetime.now(timezone.utc) if submit else None
    application.required_documents = list(settings.REQUIRED_DOCUMENTS)

    if submit:
        absent = eligibility_service.missing_fields(application)
        if absent:
            raise HTTPException(
                status_code=422,
                detail={
                    "message": "Mandatory academic fields are missing.",
                    "missing_fields": absent,
                },
            )
        if program and program.required_subjects:
            provided = application.subject_scores or {}
            missing_subjects = [
                requirement["subject"]
                for requirement in program.required_subjects
                if requirement.get("subject") not in provided
            ]
            if missing_subjects:
                raise HTTPException(
                    status_code=422,
                    detail={
                        "message": "Required subject marks are missing.",
                        "missing_fields": missing_subjects,
                    },
                )

    recalculate(db, application, program, user)
    db.add(application)
    db.flush()
    if application.department:
        merit_service.recalculate_department(db, application.department, user.username)

    db.add(
        ApplicationStatusHistory(
            application_id=application.id,
            old_status="Draft",
            new_status=application.status,
            changed_by=user.username,
            actor_role=user.role,
            notes="Application created" if submit else "Draft saved",
        )
    )
    audit.log(
        db,
        "application.create",
        "application",
        application.application_code,
        {"submitted": submit, "program_id": program.id if program else None},
        actor=user,
        request=request,
    )

    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=409, detail="Duplicate application for this programme and year.")

    db.refresh(application)

    if submit:
        await notifications.notify_user(
            db,
            user.id,
            application.id,
            "application.submitted",
            "Application submitted",
            f"Application {application.application_code} was submitted successfully.",
        )
        await notifications.notify_admins(
            db,
            application.id,
            "application.new",
            "New application submitted",
            f"{application.applicant_name} submitted {application.application_code}.",
            application.application_code,
        )
        db.commit()

    await manager.publish(
        {"type": "dashboard.refresh", "application_id": application.id},
        ["role:admin", f"user:{user.id}"],
    )
    return application


async def change_status(
    db: Session,
    application: Application,
    new_status: str,
    user: User,
    notes: str | None = None,
    request: Any = None,
) -> Application:
    if new_status not in VALID_STATUSES:
        raise HTTPException(status_code=400, detail=f"Invalid status. Must be one of {VALID_STATUSES}")

    old_status = application.status
    if old_status in TERMINAL_STATUSES:
        raise HTTPException(status_code=409, detail=f"{old_status} applications are final.")
    if new_status not in TRANSITIONS.get(old_status, set()):
        raise HTTPException(
            status_code=409,
            detail=f"Transition from '{old_status}' to '{new_status}' is not permitted.",
        )

    application.status = new_status
    application.updated_at = datetime.now(timezone.utc)
    application.version = (application.version or 1) + 1
    if new_status in TERMINAL_STATUSES:
        application.decided_at = datetime.now(timezone.utc)

    db.add(
        ApplicationStatusHistory(
            application_id=application.id,
            old_status=old_status,
            new_status=new_status,
            changed_by=user.username,
            actor_role=user.role,
            notes=notes,
        )
    )
    audit.log(
        db,
        "application.status_change",
        "application",
        application.application_code,
        {"from": old_status, "to": new_status, "notes": notes},
        actor=user,
        request=request,
    )

    try:
        db.commit()
    except Exception:
        db.rollback()
        raise

    db.refresh(application)
    if application.department:
        merit_service.recalculate_department(db, application.department, user.username)

    await notifications.notify_user(
        db,
        application.user_id,
        application.id,
        "application.status_changed",
        f"Status changed to {new_status}",
        f"Application {application.application_code} is now '{new_status}'.",
    )
    await manager.publish(
        {
            "type": "application.status_changed",
            "application_id": application.id,
            "application_code": application.application_code,
            "old_status": old_status,
            "new_status": new_status,
        },
        ["role:admin", f"user:{application.user_id}"],
    )
    db.commit()
    return application


async def update_academics(
    db: Session,
    application: Application,
    payload: dict[str, Any],
    user: User,
    request: Any = None,
) -> Application:
    if application.status == "Draft" and not payload.get("submit"):
        raise HTTPException(status_code=409, detail="Submit the draft before editing academic details.")
    if application.status in TERMINAL_STATUSES:
        raise HTTPException(status_code=409, detail="Finalised applications cannot be edited.")

    allowed = {
        "gre_score",
        "toefl_score",
        "cgpa",
        "university_rating",
        "sop",
        "lor",
        "research",
        "subject_scores",
        "statement",
        "contact_email",
    }
    for key, value in payload.items():
        if key in allowed:
            setattr(application, key, value)

    program = _program_for(db, application.program_id)
    recalculate(db, application, program, user)
    if application.department:
        merit_service.recalculate_department(db, application.department, user.username)
    audit.log(
        db,
        "application.update",
        "application",
        application.application_code,
        {"fields": sorted(allowed.intersection(payload))},
        actor=user,
        request=request,
    )
    db.commit()
    db.refresh(application)

    await manager.publish(
        {
            "type": "application.updated",
            "application_id": application.id,
            "application_code": application.application_code,
        },
        ["role:admin", f"user:{application.user_id}"],
    )
    return application


def to_dict(application: Application) -> dict[str, Any]:
    return {
        "id": application.id,
        "application_code": application.application_code,
        "applicant_name": application.applicant_name,
        "user_id": application.user_id,
        "program_id": application.program_id,
        "department": application.department,
        "academic_year": application.academic_year,
        "gre_score": application.gre_score,
        "toefl_score": application.toefl_score,
        "cgpa": application.cgpa,
        "university_rating": application.university_rating,
        "sop": application.sop,
        "lor": application.lor,
        "research": application.research,
        "subject_scores": application.subject_scores,
        "statement": application.statement,
        "contact_email": application.contact_email,
        "status": application.status,
        "eligibility": application.eligibility,
        "eligibility_reason": application.eligibility_reason,
        "eligibility_details": application.eligibility_details,
        "admission_probability": application.admission_probability,
        "admission_score": application.admission_score,
        "prediction_category": application.prediction_category,
        "prediction_model": application.prediction_model,
        "prediction_version": application.prediction_version,
        "prediction_confidence": application.prediction_confidence,
        "prediction_contributions": application.prediction_contributions,
        "predicted_at": application.predicted_at.isoformat() if application.predicted_at else None,
        "merit_score": application.merit_score,
        "merit_rank": application.merit_rank,
        "merit_explanation": application.merit_explanation,
        "required_documents": application.required_documents,
        "documents_verified": bool(application.documents_verified),
        "submitted_at": application.submitted_at.isoformat() if application.submitted_at else None,
        "decided_at": application.decided_at.isoformat() if application.decided_at else None,
        "decision_notes": application.decision_notes,
        "created_at": application.created_at.isoformat() if application.created_at else None,
        "updated_at": application.updated_at.isoformat() if application.updated_at else None,
        "version": application.version,
    }
