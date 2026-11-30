"""Dashboard aggregates computed from persisted application rows only."""
from __future__ import annotations

from datetime import datetime, timedelta, timezone
from typing import Any

from sqlalchemy import func
from sqlalchemy.orm import Session

from app.models.application import Application, Document
from app.models.program import Program
from app.services.eligibility import MANDATORY_FIELDS

STATUS_KEYS = [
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


def _counts_by(db: Session, column) -> dict[str, int]:
    rows = db.query(column, func.count(Application.id)).group_by(column).all()
    return {str(key): int(value) for key, value in rows if key is not None}


def dashboard(db: Session) -> dict[str, Any]:
    total = db.query(Application).count()
    by_status = _counts_by(db, Application.status)
    by_eligibility = _counts_by(db, Application.eligibility)
    by_prediction = _counts_by(db, Application.prediction_category)
    by_department = {
        str(key): int(value)
        for key, value in db.query(Application.department, func.count(Application.id))
        .group_by(Application.department)
        .all()
        if key
    }

    since = datetime.now(timezone.utc) - timedelta(days=7)
    new_last_7_days = (
        db.query(func.count(Application.id))
        .filter(Application.submitted_at >= since)
        .scalar()
        or 0
    )

    if db.bind.dialect.name == "sqlite":
        month_expr = func.strftime("%Y-%m", Application.submitted_at)
    else:
        month_expr = func.to_char(Application.submitted_at, "YYYY-MM")
    trend_rows = (
        db.query(month_expr.label("month"), func.count(Application.id))
        .filter(Application.submitted_at.isnot(None))
        .group_by("month")
        .order_by("month")
        .all()
    )

    predicted = db.query(func.count(Application.id)).filter(Application.admission_probability.isnot(None)).scalar() or 0
    average_probability = (
        db.query(func.avg(Application.admission_probability))
        .filter(Application.admission_probability.isnot(None))
        .scalar()
    )

    return {
        "total_applications": total,
        "new_last_7_days": int(new_last_7_days),
        "under_review": by_status.get("Under Review", 0),
        "eligible": by_eligibility.get("Eligible", 0),
        "ineligible": by_eligibility.get("Not Eligible", 0),
        "incomplete": by_eligibility.get("Incomplete", 0),
        "approved": by_status.get("Approved", 0),
        "rejected": by_status.get("Rejected", 0),
        "by_status": {status: by_status.get(status, 0) for status in STATUS_KEYS},
        "by_eligibility": by_eligibility,
        "by_department": by_department,
        "prediction_distribution": by_prediction,
        "prediction_coverage": {
            "predicted_applications": int(predicted),
            "unpredicted_applications": total - int(predicted),
            "mean_probability": round(float(average_probability), 4) if average_probability is not None else None,
        },
        "application_trend": [
            {"month": month, "applications": int(count)} for month, count in trend_rows
        ],
        "documents_pending": int(
            db.query(func.count(Document.id)).filter(Document.status == "Pending").scalar() or 0
        ),
        "active_programs": int(
            db.query(func.count(Program.id)).filter(Program.is_active.is_(True)).scalar() or 0
        ),
        "mandatory_academic_fields": sorted(MANDATORY_FIELDS),
        "generated_at": datetime.now(timezone.utc).isoformat(),
    }
