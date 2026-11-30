from datetime import datetime, timezone

from sqlalchemy import (
    JSON,
    Boolean,
    Column,
    DateTime,
    Float,
    ForeignKey,
    Integer,
    String,
    Text,
)
from sqlalchemy.orm import relationship

from app.db.database import Base


def utcnow() -> datetime:
    return datetime.now(timezone.utc)


class Application(Base):
    __tablename__ = "applications"

    # Indexes are created by app.db.migrations so they can be added to the
    # pre-existing SQLite table as well as to a fresh database.
    id = Column(Integer, primary_key=True, index=True)
    application_code = Column(String(24), nullable=True)

    # Ownership: every application belongs to exactly one student account.
    user_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    student_id = Column(Integer, ForeignKey("students.id"), nullable=True)

    program_id = Column(Integer, ForeignKey("programs.id"), nullable=True)
    department = Column(String(120), nullable=True)
    academic_year = Column(String(9), nullable=True)

    applicant_name = Column(String(160), nullable=False)
    contact_email = Column(String(160), nullable=True)

    # Academic inputs (the seven features used by the trained admission model).
    gre_score = Column(Float)
    toefl_score = Column(Float)
    cgpa = Column(Float)
    university_rating = Column(Integer)
    sop = Column(Float)
    lor = Column(Float)
    research = Column(Integer)
    # Per-subject marks (0-100), used for profiling and recommendations.
    subject_scores = Column(JSON)
    statement = Column(Text)

    status = Column(String(32), default="Draft", nullable=False)
    eligibility = Column(String(32), default="Pending", nullable=False)
    eligibility_reason = Column(Text)
    eligibility_details = Column(JSON)

    # ML output (advisory only, never an admission guarantee).
    admission_probability = Column(Float)
    prediction_category = Column(String(32))
    prediction_model = Column(String(64))
    prediction_version = Column(String(64))
    prediction_confidence = Column(Float)
    prediction_contributions = Column(JSON)
    predicted_at = Column(DateTime(timezone=True))

    # Legacy field kept for backwards compatibility with existing clients.
    admission_score = Column(Float)

    merit_score = Column(Float)
    merit_rank = Column(Integer)
    merit_explanation = Column(JSON)

    required_documents = Column(JSON)
    documents_verified = Column(Boolean, default=False)

    submitted_at = Column(DateTime(timezone=True))
    decided_at = Column(DateTime(timezone=True))
    decision_notes = Column(Text)

    version = Column(Integer, default=1, nullable=False)

    created_at = Column(DateTime(timezone=True), default=utcnow)
    updated_at = Column(DateTime(timezone=True), default=utcnow, onupdate=utcnow)

    documents = relationship("Document", back_populates="application", cascade="all, delete-orphan")
    history = relationship(
        "ApplicationStatusHistory",
        back_populates="application",
        cascade="all, delete-orphan",
        order_by="ApplicationStatusHistory.id",
    )


class ApplicationStatusHistory(Base):
    __tablename__ = "application_status_history"

    id = Column(Integer, primary_key=True, index=True)
    application_id = Column(Integer, ForeignKey("applications.id"), nullable=False)
    old_status = Column(String(32))
    new_status = Column(String(32), nullable=False)
    changed_by = Column(String(120))
    actor_role = Column(String(32))
    notes = Column(Text)
    changed_at = Column(DateTime(timezone=True), default=utcnow)

    application = relationship("Application", back_populates="history")


class Document(Base):
    __tablename__ = "documents"

    id = Column(Integer, primary_key=True, index=True)
    application_id = Column(Integer, ForeignKey("applications.id"), nullable=False, index=True)
    doc_type = Column(String(64), nullable=False)
    original_filename = Column(String(255), nullable=False)
    stored_filename = Column(String(255), nullable=False, unique=True)
    content_type = Column(String(120))
    size_bytes = Column(Integer, nullable=False)
    sha256 = Column(String(64), nullable=False, index=True)
    status = Column(String(24), default="Pending", nullable=False)
    uploaded_by = Column(Integer, ForeignKey("users.id"))
    uploaded_at = Column(DateTime(timezone=True), default=utcnow)
    reviewed_by = Column(String(120))
    reviewed_at = Column(DateTime(timezone=True))
    review_notes = Column(Text)

    application = relationship("Application", back_populates="documents")
