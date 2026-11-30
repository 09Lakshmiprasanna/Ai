from datetime import datetime, timezone

from sqlalchemy import JSON, Column, DateTime, Float, ForeignKey, Integer, String

from app.db.database import Base


def utcnow() -> datetime:
    return datetime.now(timezone.utc)


class Student(Base):
    __tablename__ = "students"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=True, index=True)
    name = Column(String(160), nullable=False)
    gre_score = Column(Float)
    toefl_score = Column(Float)
    university_rating = Column(Integer)
    sop = Column(Float)
    lor = Column(Float)
    cgpa = Column(Float)
    research = Column(Integer)
    study_time = Column(Float)
    absences = Column(Integer)
    failures = Column(Integer)
    created_at = Column(DateTime(timezone=True), default=utcnow)


class Prediction(Base):
    __tablename__ = "predictions"

    id = Column(Integer, primary_key=True, index=True)
    student_id = Column(Integer)
    application_id = Column(Integer, index=True)
    user_id = Column(Integer, index=True)
    model_name = Column(String(64))
    model_version = Column(String(64))
    prediction_type = Column(String(48))
    result = Column(JSON)
    created_at = Column(DateTime(timezone=True), default=utcnow)
