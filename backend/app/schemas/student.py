from datetime import datetime
from typing import Optional

from pydantic import BaseModel, ConfigDict, Field


class StudentCreate(BaseModel):
    name: str = Field(min_length=2, max_length=160)
    gre_score: Optional[float] = Field(None, ge=260, le=340)
    toefl_score: Optional[float] = Field(None, ge=0, le=120)
    university_rating: Optional[int] = Field(None, ge=1, le=5)
    sop: Optional[float] = Field(None, ge=1, le=5)
    lor: Optional[float] = Field(None, ge=1, le=5)
    cgpa: Optional[float] = Field(None, ge=0, le=10)
    research: Optional[int] = Field(None, ge=0, le=1)
    study_time: Optional[float] = Field(None, ge=0, le=4)
    absences: Optional[int] = Field(None, ge=0)
    failures: Optional[int] = Field(None, ge=0)


class StudentResponse(StudentCreate):
    model_config = ConfigDict(from_attributes=True)

    id: int
    user_id: Optional[int] = None
    created_at: datetime


class PredictionRequest(BaseModel):
    gre_score: float = Field(ge=260, le=340)
    toefl_score: float = Field(ge=0, le=120)
    university_rating: int = Field(ge=1, le=5)
    sop: float = Field(ge=1, le=5)
    lor: float = Field(ge=1, le=5)
    cgpa: float = Field(ge=0, le=10)
    research: int = Field(ge=0, le=1)


class PredictionResponse(BaseModel):
    prediction_id: int
    model_name: str
    model_version: str
    admission_probability: float
    predicted_outcome: str
    category: str
    feature_importance: dict
    contributions: list[dict]
    explanation: Optional[str]
    explanation_method: Optional[str]
    confidence: dict
    out_of_distribution: list[dict]
    disclaimer: str
    timestamp: str
