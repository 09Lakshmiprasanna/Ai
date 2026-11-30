from datetime import datetime, timezone

from sqlalchemy import JSON, Boolean, Column, DateTime, Float, Integer, String

from app.db.database import Base


def utcnow() -> datetime:
    return datetime.now(timezone.utc)


class Program(Base):
    """An academic programme with configurable admission criteria.

    All eligibility thresholds live here (not in code) so admissions staff can
    adjust them without a deployment.
    """

    __tablename__ = "programs"

    id = Column(Integer, primary_key=True, index=True)
    code = Column(String(24), unique=True, index=True, nullable=False)
    name = Column(String(160), nullable=False)
    department = Column(String(120), nullable=False, index=True)
    degree_level = Column(String(32), default="Masters")

    min_cgpa = Column(Float, default=7.0)
    min_gre = Column(Float)
    min_toefl = Column(Float)
    min_sop = Column(Float)
    min_lor = Column(Float)
    require_research = Column(Boolean, default=False)

    # [{"subject": "Mathematics", "min_score": 70}]
    required_subjects = Column(JSON, default=list)
    # [{"subject": "Physics", "weight": 0.5}] — used by the recommender.
    preferred_subjects = Column(JSON, default=list)

    seats = Column(Integer, default=30)
    is_active = Column(Boolean, default=True)

    created_at = Column(DateTime(timezone=True), default=utcnow)
