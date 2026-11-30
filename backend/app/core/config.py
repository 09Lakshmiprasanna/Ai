import os
from typing import Optional
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    APP_NAME: str = "Academic Admission System"
    APP_VERSION: str = "2.0.0"
    DEBUG: bool = False
    DATABASE_URL: str = "sqlite:///./admission.db"
    SECRET_KEY: str = "change-me-in-production-use-secure-key"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60
    CORS_ORIGINS: list[str] = ["http://localhost:5173"]
    MODEL_DIR: str = "models"

    # --- ML ---
    # Default chosen from models/regression_results.json (best held-out R2 + MAE).
    ADMISSION_MODEL: str = "linear_regression"
    PREDICTION_LOW_MAX: float = 0.50
    PREDICTION_MODERATE_MAX: float = 0.75
    PREDICTION_HIGH_MAX: float = 0.90

    # --- Eligibility defaults (overridable per program in the DB) ---
    DEFAULT_MIN_CGPA: float = 7.0
    DEFAULT_MIN_GRE: float = 290.0
    DEFAULT_MIN_TOEFL: float = 90.0

    # --- Merit ranking (explicit institutional weights, sum = 1.0) ---
    MERIT_WEIGHTS: dict[str, float] = {
        "cgpa": 0.40,
        "gre": 0.20,
        "toefl": 0.10,
        "sop": 0.10,
        "lor": 0.10,
        "research": 0.10,
    }

    # --- Documents ---
    UPLOAD_DIR: str = "uploads"
    MAX_UPLOAD_BYTES: int = 5 * 1024 * 1024
    ALLOWED_UPLOAD_EXTENSIONS: list[str] = [".pdf", ".png", ".jpg", ".jpeg"]
    REQUIRED_DOCUMENTS: list[str] = ["transcript", "degree_certificate", "identity_proof"]

    # --- Forecasting ---
    FORECAST_MIN_PERIODS: int = 6
    FORECAST_MIN_APPLICATIONS: int = 20

    # --- Rate limits ---
    RATE_LIMIT_LOGIN: str = "10/minute"
    RATE_LIMIT_WRITE: str = "60/minute"
    RATE_LIMIT_UPLOAD: str = "20/minute"

    @property
    def is_sqlite(self) -> bool:
        return self.DATABASE_URL.startswith("sqlite")


# Roles allowed to review applications and access the administration dashboard.
STAFF_ROLES = {"admin", "admissions_officer", "counselor"}

settings = Settings()

# Resolve relative model/upload paths against the backend package root so the
# app behaves the same regardless of the process working directory.
BACKEND_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
PROJECT_DIR = os.path.dirname(BACKEND_DIR)


def resolve_path(path: str) -> str:
    if os.path.isabs(path):
        return path
    return os.path.join(BACKEND_DIR, path)


def resolve_model_dir() -> str:
    candidate = resolve_path(settings.MODEL_DIR)
    if os.path.isdir(candidate):
        return candidate
    return os.path.join(PROJECT_DIR, settings.MODEL_DIR)
