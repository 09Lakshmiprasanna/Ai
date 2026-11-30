from typing import Any, Optional

from pydantic import BaseModel, ConfigDict, Field


class ProgramCreate(BaseModel):
    code: str = Field(min_length=2, max_length=24)
    name: str = Field(min_length=2, max_length=160)
    department: str = Field(min_length=2, max_length=120)
    degree_level: str = "Masters"
    min_cgpa: float = Field(default=7.0, ge=0, le=10)
    min_gre: Optional[float] = Field(default=None, ge=0, le=340)
    min_toefl: Optional[float] = Field(default=None, ge=0, le=120)
    min_sop: Optional[float] = Field(default=None, ge=0, le=5)
    min_lor: Optional[float] = Field(default=None, ge=0, le=5)
    require_research: bool = False
    required_subjects: list[dict[str, Any]] = Field(default_factory=list)
    preferred_subjects: list[dict[str, Any]] = Field(default_factory=list)
    seats: int = Field(default=30, ge=0)
    is_active: bool = True


class ProgramUpdate(BaseModel):
    name: Optional[str] = None
    department: Optional[str] = None
    min_cgpa: Optional[float] = Field(default=None, ge=0, le=10)
    min_gre: Optional[float] = Field(default=None, ge=0, le=340)
    min_toefl: Optional[float] = Field(default=None, ge=0, le=120)
    min_sop: Optional[float] = Field(default=None, ge=0, le=5)
    min_lor: Optional[float] = Field(default=None, ge=0, le=5)
    require_research: Optional[bool] = None
    required_subjects: Optional[list[dict[str, Any]]] = None
    preferred_subjects: Optional[list[dict[str, Any]]] = None
    seats: Optional[int] = Field(default=None, ge=0)
    is_active: Optional[bool] = None


class ProgramResponse(ProgramCreate):
    model_config = ConfigDict(from_attributes=True)

    id: int
