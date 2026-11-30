"""Configurable, auditable merit ranking.

ML probability is deliberately excluded: merit is a transparent, deterministic
function of academic components with explicit institutional weights.
"""
from __future__ import annotations

from datetime import datetime, timezone
from typing import Any

from sqlalchemy.orm import Session

from app.core.config import settings
from app.models.application import Application
from app.models.communication import AuditLog

# Applications that participate in the ranking pool.
RANKABLE_STATUSES = {"Submitted", "Under Review", "Documents Pending", "Eligible", "Shortlisted", "Approved"}
COMPONENT_FIELDS = ("cgpa", "gre", "toefl", "sop", "lor", "research")
SOURCE_FIELDS = {
    "cgpa": "cgpa",
    "gre": "gre_score",
    "toefl": "toefl_score",
    "sop": "sop",
    "lor": "lor",
    "research": "research",
}


def _component_values(application: Application) -> dict[str, float | None]:
    cgpa = application.cgpa
    gre = application.gre_score
    toefl = application.toefl_score
    sop = application.sop
    lor = application.lor
    research = application.research
    return {
        "cgpa": (float(cgpa) / 10.0) if cgpa is not None else None,
        "gre": (max(0.0, min(1.0, (float(gre) - 260.0) / 80.0))) if gre is not None else None,
        "toefl": (max(0.0, min(1.0, float(toefl) / 120.0))) if toefl is not None else None,
        "sop": (max(0.0, min(1.0, float(sop) / 5.0))) if sop is not None else None,
        "lor": (max(0.0, min(1.0, float(lor) / 5.0))) if lor is not None else None,
        "research": float(int(research)) if research is not None else None,
    }


def compute_merit(application: Application, weights: dict[str, float] | None = None) -> dict[str, Any]:
    weights = weights or settings.MERIT_WEIGHTS
    raw = _component_values(application)
    missing = [field for field in COMPONENT_FIELDS if raw[field] is None]

    if missing:
        return {
            "merit_score": None,
            "complete": False,
            "missing_components": missing,
            "explanation": {
                "method": "weighted academic components",
                "weights": weights,
                "note": "Merit cannot be computed until all components are present.",
            },
        }

    components = {
        field: {
            "raw": getattr(application, SOURCE_FIELDS[field]),
            "normalised": round(raw[field] * 100, 2),
            "weight": weights.get(field, 0.0),
            "contribution": round(raw[field] * weights.get(field, 0.0) * 100, 2),
        }
        for field in COMPONENT_FIELDS
    }
    score = round(sum(components[f]["contribution"] for f in COMPONENT_FIELDS), 2)

    return {
        "merit_score": score,
        "complete": True,
        "missing_components": [],
        "explanation": {
            "method": "weighted academic components",
            "weights": weights,
            "components": components,
            "tie_breakers": ["CGPA (desc)", "GRE (desc)", "Research (desc)", "Submission time (asc)"],
            "excludes": "ML admission probability is not part of the merit score.",
            "note": "Score is a 0-100 weighted sum of normalised academic components.",
        },
    }


def _sort_key(application: Application) -> tuple:
    return (
        -(application.merit_score or 0.0),
        -(application.cgpa or 0.0),
        -(application.gre_score or 0.0),
        -(application.research or 0),
        application.submitted_at or application.created_at or datetime.min.replace(tzinfo=timezone.utc),
        application.id,
    )


def recalculate_department(db: Session, department: str, actor: str | None = None) -> dict[str, Any]:
    """Recompute merit scores and ranks for one department and record changes."""
    applications = (
        db.query(Application)
        .filter(Application.department == department)
        .filter(Application.status.in_(RANKABLE_STATUSES))
        .filter(Application.eligibility == "Eligible")
        .all()
    )

    previous = {app.id: app.merit_rank for app in applications}

    for application in applications:
        merit = compute_merit(application)
        application.merit_score = merit["merit_score"]
        application.merit_explanation = merit["explanation"] if merit["merit_score"] is not None else merit["explanation"]
        application.merit_rank = None

    ranked = sorted([a for a in applications if a.merit_score is not None], key=_sort_key)
    for position, application in enumerate(ranked, start=1):
        application.merit_rank = position

    changes = [
        {
            "application_id": app.id,
            "application_code": app.application_code,
            "previous_rank": previous.get(app.id),
            "new_rank": app.merit_rank,
            "merit_score": app.merit_score,
        }
        for app in applications
        if previous.get(app.id) != app.merit_rank
    ]

    if changes:
        db.add(
            AuditLog(
                actor_username=actor or "system",
                actor_role="system",
                action="merit.recalculate",
                entity_type="department",
                entity_id=department,
                details={"changes": changes},
            )
        )

    db.commit()

    return {
        "department": department,
        "ranked_count": len(ranked),
        "unranked_count": len(applications) - len(ranked),
        "changes": changes,
    }


def ranking_for_department(db: Session, department: str) -> list[dict[str, Any]]:
    applications = (
        db.query(Application)
        .filter(Application.department == department)
        .filter(Application.merit_rank.isnot(None))
        .order_by(Application.merit_rank.asc())
        .all()
    )
    return [
        {
            "rank": app.merit_rank,
            "application_id": app.id,
            "application_code": app.application_code,
            "applicant_name": app.applicant_name,
            "merit_score": app.merit_score,
            "cgpa": app.cgpa,
            "gre_score": app.gre_score,
            "research": app.research,
            "status": app.status,
            "explanation": app.merit_explanation,
        }
        for app in applications
    ]
