"""Department-wise admission demand forecasting from stored applications only.

Uses a least-squares trend over observed monthly submission counts. Returns an
explicit ``insufficient_data`` verdict rather than inventing a forecast when the
history is too short.
"""
from __future__ import annotations

from typing import Any

import numpy as np
from sqlalchemy import func
from sqlalchemy.orm import Session

from app.core.config import settings
from app.models.application import Application
from app.models.program import Program


def _period_expression():
    if settings.is_sqlite:
        return func.strftime("%Y-%m", Application.submitted_at)
    return func.to_char(Application.submitted_at, "YYYY-MM")


def _observed_periods(db: Session, department: str) -> list[tuple[str, int]]:
    rows = (
        db.query(_period_expression().label("period"), func.count(Application.id))
        .filter(Application.department == department)
        .filter(Application.submitted_at.isnot(None))
        .group_by("period")
        .order_by("period")
        .all()
    )
    return [(period, int(count)) for period, count in rows if period]


def forecast_department(db: Session, department: str) -> dict[str, Any]:
    periods = _observed_periods(db, department)
    total = sum(count for _, count in periods)
    seats = int(
        db.query(func.coalesce(func.sum(Program.seats), 0))
        .filter(Program.department == department)
        .filter(Program.is_active.is_(True))
        .scalar()
        or 0
    )

    result: dict[str, Any] = {
        "department": department,
        "observed_periods": [{"period": p, "applications": c} for p, c in periods],
        "total_observed_applications": total,
        "active_seats": seats,
        "requirements": {
            "minimum_periods": settings.FORECAST_MIN_PERIODS,
            "minimum_applications": settings.FORECAST_MIN_APPLICATIONS,
        },
    }

    if len(periods) < settings.FORECAST_MIN_PERIODS or total < settings.FORECAST_MIN_APPLICATIONS:
        result["status"] = "insufficient_data"
        result["reason"] = (
            f"Only {len(periods)} observed period(s) and {total} application(s) are available; "
            f"at least {settings.FORECAST_MIN_PERIODS} periods and "
            f"{settings.FORECAST_MIN_APPLICATIONS} applications are required."
        )
        result["limitations"] = [result["reason"], "No forecast is presented for this department."]
        result["forecast"] = None
        return result

    x = np.arange(len(periods), dtype=float)
    y = np.array([count for _, count in periods], dtype=float)
    slope, intercept = np.polyfit(x, y, 1)
    fitted = slope * x + intercept
    residuals = y - fitted
    residual_sd = float(np.std(residuals, ddof=1)) if len(y) > 2 else 0.0

    next_index = float(len(periods))
    point = max(0.0, slope * next_index + intercept)
    margin = 1.28 * residual_sd  # 80% interval
    low = max(0.0, point - margin)
    high = point + margin

    result["status"] = "available"
    result["forecast"] = {
        "period": "next monthly period",
        "method": "ordinary least-squares linear trend on monthly submission counts",
        "point_estimate": round(point, 1),
        "interval_80": [round(low, 1), round(high, 1)],
        "trend_per_period": round(float(slope), 2),
        "residual_sd": round(residual_sd, 2),
    }
    result["seat_pressure"] = {
        "active_seats": seats,
        "forecast_exceeds_seats": bool(seats and point > seats),
        "estimated_gap": round(max(0.0, point - seats), 1) if seats else None,
        "note": (
            "Seats are the sum of active programme seats in this department; actual intake "
            "may differ and is subject to institutional approval."
        ),
    }
    result["limitations"] = [
        "A short linear trend cannot capture seasonality, policy changes or application cycles.",
        "The 80% interval reflects historical residual variation, not a guarantee of future demand.",
        "Forecasts are advisory and must not be used as the sole basis for admission decisions.",
    ]
    return result


def forecast_all(db: Session) -> dict[str, Any]:
    departments = [
        value
        for (value,) in db.query(Application.department)
        .filter(Application.department.isnot(None))
        .distinct()
        .all()
    ]
    program_departments = [
        value for (value,) in db.query(Program.department).distinct().all()
    ]
    departments = sorted(set(departments) | set(program_departments))
    return {
        "departments": [forecast_department(db, department) for department in departments],
        "generated_from": "applications.submitted_at and programs.seats",
    }
