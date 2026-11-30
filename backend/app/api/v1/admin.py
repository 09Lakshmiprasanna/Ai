from fastapi import APIRouter, Depends

from app.core.auth import require_staff
from app.db.database import get_db
from app.services import audit, dashboard as dashboard_service, forecast as forecast_service, merit as merit_service

router = APIRouter()


@router.get("/dashboard")
def admin_dashboard(db=Depends(get_db), user=Depends(require_staff)):
    return dashboard_service.dashboard(db)


@router.get("/merit/{department}")
def merit_ranking(department: str, db=Depends(get_db), user=Depends(require_staff)):
    return {
        "department": department,
        "ranking": merit_service.ranking_for_department(db, department),
        "method": "Configured academic weights; ML probability excluded.",
    }


@router.post("/merit/{department}/recalculate")
def recalculate_merit(department: str, db=Depends(get_db), user=Depends(require_staff)):
    return merit_service.recalculate_department(db, department, user.username)


@router.get("/forecast")
def demand_forecast(db=Depends(get_db), user=Depends(require_staff)):
    return forecast_service.forecast_all(db)


@router.get("/documents")
def pending_documents(status: str | None = "Pending", limit: int = 200, db=Depends(get_db), user=Depends(require_staff)):
    from app.models.application import Application, Document

    query = db.query(Document).order_by(Document.uploaded_at.desc())
    if status:
        query = query.filter(Document.status == status)
    rows = query.limit(min(max(limit, 1), 500)).all()
    result = []
    for row in rows:
        application = db.query(Application).filter(Application.id == row.application_id).first()
        result.append(
            {
                "id": row.id,
                "application_id": row.application_id,
                "application_code": application.application_code if application else None,
                "applicant_name": application.applicant_name if application else None,
                "doc_type": row.doc_type,
                "original_filename": row.original_filename,
                "status": row.status,
                "sha256": row.sha256,
                "uploaded_at": row.uploaded_at.isoformat() if row.uploaded_at else None,
                "reviewed_by": row.reviewed_by,
                "review_notes": row.review_notes,
            }
        )
    return result


@router.get("/audit")
def audit_log(limit: int = 200, db=Depends(get_db), user=Depends(require_staff)):
    rows = (
        db.query(audit.AuditLog)
        .order_by(audit.AuditLog.created_at.desc())
        .limit(min(max(limit, 1), 1000))
        .all()
    )
    return [audit.to_dict(row) for row in rows]


@router.get("/merit/{department}/history")
def merit_history(department: str, limit: int = 100, db=Depends(get_db), user=Depends(require_staff)):
    rows = (
        db.query(audit.AuditLog)
        .filter(audit.AuditLog.action == "merit.recalculate")
        .filter(audit.AuditLog.entity_id == department)
        .order_by(audit.AuditLog.created_at.desc())
        .limit(min(max(limit, 1), 500))
        .all()
    )
    return [audit.to_dict(row) for row in rows]
