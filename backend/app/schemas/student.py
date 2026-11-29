from pydantic import BaseModel, Field
from typing import Optional, List


class StudentCreate(BaseModel):
    name: str
    gre_score: Optional[float] = Field(None, ge=260, le=340)
    toefl_score: Optional[float] = Field(None, ge=0, le=120)
    university_rating: Optional[int] = Field(None, ge=1, le=5)
    sop: Optional[float] = Field(None, ge=1, le=5)
    lor: Optional[float] = Field(None, ge=1, le=5)
    cgpa: Optional[float] = Field(None, ge=0, le=10)
    research: Optional[int] = Field(None, ge=0, le=1)
    study_time: Optional[float] = None
    absences: Optional[int] = None
    failures: Optional[int] = None


from datetime import datetime

class StudentResponse(StudentCreate):
    id: int
    created_at: datetime

    class Config:
        from_attributes = True


class PredictionRequest(BaseModel):
    gre_score: float = Field(..., ge=260, le=340)
    toefl_score: float = Field(..., ge=0, le=120)
    university_rating: int = Field(..., ge=1, le=5)
    sop: float = Field(..., ge=1, le=5)
    lor: float = Field(..., ge=1, le=5)
    cgpa: float = Field(..., ge=0, le=10)
    research: int = Field(..., ge=0, le=1)


class PredictionResponse(BaseModel):
    prediction_id: int
    model_name: str
    admission_probability: float
    predicted_outcome: str
    feature_importance: dict
    explanation: str
    disclaimer: str
    timestamp: str