from datetime import datetime
from typing import Any, Optional

from pydantic import BaseModel, ConfigDict, Field

from app.services.applications import VALID_STATUSES


class ApplicationCreate(BaseModel):
    applicant_name: str = Field(min_length=2, max_length=160)
    program_id: Optional[int] = None
    academic_year: Optional[str] = Field(default=None, max_length=9)
    department: Optional[str] = Field(default=None, max_length=120)
    contact_email: Optional[str] = Field(default=None, max_length=160)
    gre_score: Optional[float] = Field(None, ge=260, le=340)
    toefl_score: Optional[float] = Field(None, ge=0, le=120)
    cgpa: Optional[float] = Field(None, ge=0, le=10)
    university_rating: Optional[int] = Field(None, ge=1, le=5)
    sop: Optional[float] = Field(None, ge=1, le=5)
    lor: Optional[float] = Field(None, ge=1, le=5)
    research: Optional[int] = Field(None, ge=0, le=1)
    subject_scores: Optional[dict[str, float]] = None
    statement: Optional[str] = Field(default=None, max_length=4000)
    submit: bool = True


class ApplicationUpdate(BaseModel):
    gre_score: Optional[float] = Field(None, ge=260, le=340)
    toefl_score: Optional[float] = Field(None, ge=0, le=120)
    cgpa: Optional[float] = Field(None, ge=0, le=10)
    university_rating: Optional[int] = Field(None, ge=1, le=5)
    sop: Optional[float] = Field(None, ge=1, le=5)
    lor: Optional[float] = Field(None, ge=1, le=5)
    research: Optional[int] = Field(None, ge=0, le=1)
    subject_scores: Optional[dict[str, float]] = None
    statement: Optional[str] = Field(default=None, max_length=4000)
    contact_email: Optional[str] = Field(default=None, max_length=160)
    submit: bool = False


class ApplicationResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    application_code: Optional[str] = None
    applicant_name: str
    user_id: Optional[int] = None
    program_id: Optional[int] = None
    department: Optional[str] = None
    academic_year: Optional[str] = None
    gre_score: Optional[float] = None
    toefl_score: Optional[float] = None
    cgpa: Optional[float] = None
    university_rating: Optional[int] = None
    sop: Optional[float] = None
    lor: Optional[float] = None
    research: Optional[int] = None
    subject_scores: Optional[dict[str, float]] = None
    statement: Optional[str] = None
    contact_email: Optional[str] = None
    status: str
    eligibility: str
    eligibility_reason: Optional[str] = None
    eligibility_details: Optional[dict[str, Any]] = None
    admission_probability: Optional[float] = None
    admission_score: Optional[float] = None
    prediction_category: Optional[str] = None
    prediction_model: Optional[str] = None
    prediction_version: Optional[str] = None
    prediction_confidence: Optional[float] = None
    prediction_contributions: Optional[dict[str, Any]] = None
    predicted_at: Optional[str] = None
    merit_score: Optional[float] = None
    merit_rank: Optional[int] = None
    merit_explanation: Optional[dict[str, Any]] = None
    required_documents: Optional[list[str]] = None
    documents_verified: bool = False
    submitted_at: Optional[str] = None
    decided_at: Optional[str] = None
    decision_notes: Optional[str] = None
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None
    version: Optional[int] = None


class StatusUpdate(BaseModel):
    new_status: str = Field(description=f"One of {VALID_STATUSES}")
    notes: Optional[str] = Field(default=None, max_length=1000)


class EligibilityResponse(BaseModel):
    status: str
    eligible: bool
    summary: str
    checks: list[dict[str, Any]]
    failed_criteria: list[str]
    criteria_source: str
