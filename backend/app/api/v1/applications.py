from typing import Any

from fastapi import APIRouter, Depends, HTTPException, Request
from sqlalchemy.orm import Session

from app.core.auth import assert_can_view, get_current_user, is_staff, require_staff
from app.core.config import settings
from app.core.limiter import limiter
from app.db.database import get_db
from app.models.application import Application, ApplicationStatusHistory
from app.models.program import Program
from app.schemas.application import (
    ApplicationCreate,
    ApplicationResponse,
    ApplicationUpdate,
    StatusUpdate,
)
from app.services import applications as application_service
from app.services import dashboard as dashboard_service
from app.services import eligibility as eligibility_service
from app.services import merit as merit_service
from app.services import ml_service
from app.services import profiling as profiling_service
from app.services import recommendation as recommendation_service

router = APIRouter()

ADVISORY_DISCLAIMER = (
    "Admission probability is an advisory estimate from historical data, not a guarantee. "
    "Final decisions follow institutional rules and authorised human review."
)


def _get_application(db: Session, app_id: int, user) -> Application:
    application = db.query(Application).filter(Application.id == app_id).first()
    if not application:
        raise HTTPException(status_code=404, detail="Application not found")
    assert_can_view(user, application.user_id)
    return application


@router.post("", response_model=ApplicationResponse, status_code=201)
@limiter.limit(settings.RATE_LIMIT_WRITE)
async def create_application(
    request: Request,
    payload: ApplicationCreate,
    db: Session = Depends(get_db),
    user=Depends(get_current_user),
):
    data = payload.model_dump(exclude={"submit"})
    return application_service.to_dict(
        await application_service.create(db, data, user, submit=payload.submit, request=request)
    )


@router.get("", response_model=list[ApplicationResponse])
def list_applications(
    status: str | None = None,
    department: str | None = None,
    limit: int = 100,
    db: Session = Depends(get_db),
    user=Depends(get_current_user),
):
    query = db.query(Application)
    if not is_staff(user):
        query = query.filter(Application.user_id == user.id)
    if status:
        query = query.filter(Application.status == status)
    if department:
        query = query.filter(Application.department == department)
    rows = query.order_by(Application.created_at.desc()).limit(min(max(limit, 1), 500)).all()
    return [application_service.to_dict(row) for row in rows]


@router.get("/analytics/summary")
def application_summary(db: Session = Depends(get_db), user=Depends(require_staff)):
    return dashboard_service.dashboard(db)


@router.get("/{app_id}", response_model=ApplicationResponse)
def get_application(app_id: int, db: Session = Depends(get_db), user=Depends(get_current_user)):
    return application_service.to_dict(_get_application(db, app_id, user))


@router.get("/{app_id}/history")
def get_status_history(app_id: int, db: Session = Depends(get_db), user=Depends(get_current_user)):
    _get_application(db, app_id, user)
    rows = (
        db.query(ApplicationStatusHistory)
        .filter(ApplicationStatusHistory.application_id == app_id)
        .order_by(ApplicationStatusHistory.id.asc())
        .all()
    )
    return [
        {
            "id": row.id,
            "old_status": row.old_status,
            "new_status": row.new_status,
            "changed_by": row.changed_by,
            "actor_role": row.actor_role,
            "notes": row.notes,
            "changed_at": row.changed_at.isoformat() if row.changed_at else None,
        }
        for row in rows
    ]


@router.get("/{app_id}/eligibility")
def get_eligibility(app_id: int, db: Session = Depends(get_db), user=Depends(get_current_user)):
    application = _get_application(db, app_id, user)
    program = db.query(Program).filter(Program.id == application.program_id).first()
    return eligibility_service.evaluate(application, program)


@router.post("/{app_id}/eligibility/recalculate")
def recalculate_eligibility(app_id: int, db: Session = Depends(get_db), user=Depends(require_staff)):
    application = _get_application(db, app_id, user)
    program = db.query(Program).filter(Program.id == application.program_id).first()
    result = application_service.recalculate(db, application, program, user)
    db.commit()
    if application.department:
        merit_service.recalculate_department(db, application.department, user.username)
    return result["eligibility"]


@router.get("/{app_id}/prediction")
def get_prediction(app_id: int, db: Session = Depends(get_db), user=Depends(get_current_user)):
    application = _get_application(db, app_id, user)
    contributions = application.prediction_contributions or {}
    return {
        "model_name": application.prediction_model,
        "model_version": application.prediction_version,
        "admission_probability": application.admission_probability,
        "category": application.prediction_category,
        "predicted_at": application.predicted_at.isoformat() if application.predicted_at else None,
        "confidence": {
            "level": application.prediction_confidence,
            "interval": contributions.get("interval"),
            "reliability": contributions.get("reliability"),
        },
        "contributions": contributions.get("contributions", []),
        "explanation": contributions.get("explanation"),
        "explanation_method": contributions.get("method"),
        "additivity_verified": contributions.get("additivity_verified"),
        "out_of_distribution": contributions.get("out_of_distribution", []),
        "disclaimer": ADVISORY_DISCLAIMER,
    }


@router.post("/{app_id}/prediction/recalculate")
def recalculate_prediction(app_id: int, db: Session = Depends(get_db), user=Depends(require_staff)):
    application = _get_application(db, app_id, user)
    outcome = ml_service.apply_to_application(application)
    if outcome is None:
        raise HTTPException(status_code=422, detail="Academic information is incomplete for a prediction.")
    db.commit()
    return outcome


@router.get("/{app_id}/profile")
def get_profile(app_id: int, db: Session = Depends(get_db), user=Depends(get_current_user)):
    application = _get_application(db, app_id, user)
    program = db.query(Program).filter(Program.id == application.program_id).first()
    return profiling_service.build_profile(application, program)


@router.get("/{app_id}/recommendations")
def get_recommendations(app_id: int, db: Session = Depends(get_db), user=Depends(get_current_user)):
    application = _get_application(db, app_id, user)
    programs = db.query(Program).filter(Program.is_active.is_(True)).all()
    return recommendation_service.recommend(application, programs)


@router.put("/{app_id}/academics", response_model=ApplicationResponse)
@limiter.limit(settings.RATE_LIMIT_WRITE)
async def update_academics(
    request: Request,
    app_id: int,
    payload: ApplicationUpdate,
    db: Session = Depends(get_db),
    user=Depends(get_current_user),
):
    application = _get_application(db, app_id, user)
    if not is_staff(user) and application.user_id != user.id:  # defensive; ownership already checked
        raise HTTPException(status_code=403, detail="Not permitted")
    if not is_staff(user) and application.status not in {"Draft", "Submitted", "Under Review", "Documents Pending"}:
        raise HTTPException(status_code=409, detail="This application can no longer be edited by the applicant.")

    data = payload.model_dump(exclude_none=True, exclude={"submit"})
    updated = await application_service.update_academics(db, application, data, user, request)
    return application_service.to_dict(updated)


@router.post("/{app_id}/submit", response_model=ApplicationResponse)
@limiter.limit(settings.RATE_LIMIT_WRITE)
async def submit_draft(
    request: Request,
    app_id: int,
    db: Session = Depends(get_db),
    user=Depends(get_current_user),
):
    application = _get_application(db, app_id, user)
    if not is_staff(user) and application.user_id != user.id:
        raise HTTPException(status_code=403, detail="Not permitted")
    if application.status != "Draft":
        raise HTTPException(status_code=409, detail="Only drafts can be submitted here.")
    absent = eligibility_service.missing_fields(application)
    if absent:
        raise HTTPException(
            status_code=422,
            detail={"message": "Mandatory academic fields are missing.", "missing_fields": absent},
        )
    updated = await application_service.change_status(db, application, "Submitted", user, "Draft submitted", request)
    return application_service.to_dict(updated)


@router.put("/{app_id}/status", response_model=ApplicationResponse)
@limiter.limit(settings.RATE_LIMIT_WRITE)
async def update_status(
    request: Request,
    app_id: int,
    payload: StatusUpdate,
    db: Session = Depends(get_db),
    user=Depends(require_staff),
):
    application = _get_application(db, app_id, user)
    updated = await application_service.change_status(
        db, application, payload.new_status, user, payload.notes, request
    )
    return application_service.to_dict(updated)
