"""ML inference adapter: turns an application into a versioned, explained prediction."""
from __future__ import annotations

from datetime import datetime, timezone
from typing import Any

from ml.explainability import ExplanationUnavailable, explain
from ml.predict_regression import PredictionInputError, predict

from app.core.config import settings
from app.models.application import Application


def categorize(probability: float) -> str:
    if probability < settings.PREDICTION_LOW_MAX:
        return "Low"
    if probability < settings.PREDICTION_MODERATE_MAX:
        return "Moderate"
    if probability < settings.PREDICTION_HIGH_MAX:
        return "High"
    return "Very High"


def _features(application: Application) -> dict[str, Any]:
    return {
        "gre_score": application.gre_score,
        "toefl_score": application.toefl_score,
        "university_rating": application.university_rating,
        "sop": application.sop,
        "lor": application.lor,
        "cgpa": application.cgpa,
        "research": application.research,
    }


def run_prediction(application: Application, model_name: str | None = None) -> dict[str, Any]:
    """Compute prediction + explanation. Raises PredictionInputError on bad input."""
    name = model_name or settings.ADMISSION_MODEL
    features = _features(application)

    result = predict(features, name)
    category = categorize(result["admission_probability"])

    explanation: dict[str, Any] | None = None
    explanation_error: str | None = None
    try:
        explanation = explain(features, name)
    except (ExplanationUnavailable, PredictionInputError) as exc:
        explanation_error = str(exc)

    reliability = "low" if result["out_of_distribution"] else "nominal"

    return {
        "model_name": result["model_name"],
        "model_version": result["model_version"],
        "admission_probability": result["admission_probability"],
        "raw_output": result["raw_output"],
        "clipped": result["clipped"],
        "category": category,
        "confidence": {
            "level": 0.80,
            "interval": result["uncertainty"]["interval_80"],
            "method": result["uncertainty"]["method"],
            "rmse": result["uncertainty"]["rmse"],
            "reliability": reliability,
        },
        "out_of_distribution": result["out_of_distribution"],
        "contributions": explanation["contributions"] if explanation else [],
        "explanation": explanation["explanation"] if explanation else None,
        "explanation_method": explanation["method"] if explanation else None,
        "base_value": explanation["base_value"] if explanation else None,
        "explanation_additivity_verified": explanation["additivity_verified"] if explanation else None,
        "explanation_error": explanation_error,
        "metrics": result["metrics"],
        "disclaimer": result["disclaimer"],
        "predicted_at": datetime.now(timezone.utc),
    }


def apply_to_application(application: Application, model_name: str | None = None) -> dict[str, Any] | None:
    """Persist prediction metadata on the application. Returns None if input invalid."""
    try:
        outcome = run_prediction(application, model_name)
    except PredictionInputError:
        return None

    application.admission_probability = outcome["admission_probability"]
    application.admission_score = outcome["admission_probability"]
    application.prediction_category = outcome["category"]
    application.prediction_model = outcome["model_name"]
    application.prediction_version = outcome["model_version"]
    application.prediction_confidence = outcome["confidence"]["level"]
    application.prediction_contributions = {
        "contributions": outcome["contributions"],
        "base_value": outcome["base_value"],
        "explanation": outcome["explanation"],
        "method": outcome["explanation_method"],
        "additivity_verified": outcome["explanation_additivity_verified"],
        "interval": outcome["confidence"]["interval"],
        "reliability": outcome["confidence"]["reliability"],
        "out_of_distribution": outcome["out_of_distribution"],
    }
    application.predicted_at = outcome["predicted_at"]
    return outcome
