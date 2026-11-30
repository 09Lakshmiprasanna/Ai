"""Admission-score inference for the trained graduate-admissions model.

Design rules enforced here:
* No fabricated inputs. Every model feature must be supplied and validated.
* The artifact is loaded once per process (``lru_cache``), not per request.
* Out-of-distribution values are flagged instead of silently trusted.
* Uncertainty comes from the model's own held-out test RMSE, not a guess.
"""
from __future__ import annotations

import hashlib
import json
import os
from functools import lru_cache
from typing import Any

import joblib
import numpy as np
import pandas as pd

from ml.config import MODEL_DIR, RAW_DIR

DEFAULT_MODEL = "linear_regression"

# api field -> (artifact column, hard domain minimum, hard domain maximum)
FEATURE_SPEC: dict[str, tuple[str, float, float]] = {
    "gre_score": ("GRE Score", 260, 340),
    "toefl_score": ("TOEFL Score", 0, 120),
    "university_rating": ("University Rating", 1, 5),
    "sop": ("SOP", 1, 5),
    "lor": ("LOR", 1, 5),
    "cgpa": ("CGPA", 0, 10),
    "research": ("Research", 0, 1),
}

FEATURE_LABELS: dict[str, str] = {
    "GRE Score": "GRE score",
    "TOEFL Score": "TOEFL score",
    "University Rating": "University rating",
    "SOP": "Statement of purpose",
    "LOR": "Letter of recommendation",
    "CGPA": "CGPA",
    "Research": "Research experience",
}

# 80% two-sided normal quantile, used with held-out RMSE.
_Z80 = 1.2816


class PredictionInputError(ValueError):
    """Raised when a prediction request cannot be honestly answered."""

    def __init__(self, message: str, field_errors: dict[str, str] | None = None):
        super().__init__(message)
        self.field_errors = field_errors or {}


def _artifact_path(model_name: str) -> str:
    return os.path.join(MODEL_DIR, f"reg_{model_name}.joblib")


@lru_cache(maxsize=8)
def load_artifact(model_name: str = DEFAULT_MODEL) -> dict[str, Any]:
    path = _artifact_path(model_name)
    if not os.path.exists(path):
        raise PredictionInputError(f"Model artifact not found: reg_{model_name}.joblib")

    artifact = joblib.load(path)
    with open(path, "rb") as fh:
        digest = hashlib.sha256(fh.read()).hexdigest()[:12]

    metrics: dict[str, float] = {}
    metrics_path = os.path.join(MODEL_DIR, "regression_results.json")
    if os.path.exists(metrics_path):
        with open(metrics_path) as fh:
            metrics = json.load(fh).get(model_name, {})

    artifact = dict(artifact)
    artifact["model_name"] = model_name
    artifact["model_version"] = f"{model_name}@{digest}"
    artifact["metrics"] = metrics
    artifact["path"] = path
    return artifact


@lru_cache(maxsize=4)
def training_ranges() -> dict[str, tuple[float, float]]:
    """Observed per-feature ranges in the training dataset (for OOD checks)."""
    path = os.path.join(RAW_DIR, "Admission_Predict_Ver1.1.csv")
    if not os.path.exists(path):
        return {}
    df = pd.read_csv(path)
    df.columns = df.columns.str.strip()
    ranges: dict[str, tuple[float, float]] = {}
    for column in (spec[0] for spec in FEATURE_SPEC.values()):
        if column in df.columns:
            ranges[column] = (float(df[column].min()), float(df[column].max()))
    return ranges


@lru_cache(maxsize=2)
def training_distribution() -> dict[str, dict[str, float]]:
    """Median / quartiles of the training data, for honest percentile comparisons."""
    path = os.path.join(RAW_DIR, "Admission_Predict_Ver1.1.csv")
    if not os.path.exists(path):
        return {}
    df = pd.read_csv(path)
    df.columns = df.columns.str.strip()
    stats: dict[str, dict[str, float]] = {}
    for column in (spec[0] for spec in FEATURE_SPEC.values()):
        if column not in df.columns:
            continue
        series = df[column].astype(float)
        stats[column] = {
            "median": float(series.median()),
            "p25": float(series.quantile(0.25)),
            "p75": float(series.quantile(0.75)),
            "mean": float(series.mean()),
        }
    return stats


@lru_cache(maxsize=256)
def percentile_rank(field: str, value: float) -> float | None:
    """Percentile of ``value`` within the training distribution for ``field``."""
    path = os.path.join(RAW_DIR, "Admission_Predict_Ver1.1.csv")
    column = FEATURE_SPEC.get(field, (None,))[0]
    if column is None or not os.path.exists(path):
        return None
    df = pd.read_csv(path)
    df.columns = df.columns.str.strip()
    if column not in df.columns:
        return None
    series = df[column].astype(float)
    return float((series <= value).mean() * 100)


def validate_features(features: dict[str, Any]) -> dict[str, float]:
    """Coerce and validate the seven model features. Raises on any problem."""
    errors: dict[str, str] = {}
    clean: dict[str, float] = {}

    for field, (_, low, high) in FEATURE_SPEC.items():
        value = features.get(field)
        if value is None or value == "":
            errors[field] = "This field is required for a prediction."
            continue
        try:
            number = float(value)
        except (TypeError, ValueError):
            errors[field] = "Must be a number."
            continue
        if not np.isfinite(number):
            errors[field] = "Must be a finite number."
            continue
        if number < low or number > high:
            errors[field] = f"Must be between {low:g} and {high:g}."
            continue
        clean[field] = number

    if errors:
        raise PredictionInputError("Invalid prediction input.", errors)
    return clean


def build_feature_frame(clean: dict[str, float], feature_names: list[str]) -> pd.DataFrame:
    row = {}
    for field, (column, _, _) in FEATURE_SPEC.items():
        row[column] = clean[field]
    return pd.DataFrame([[row[name] for name in feature_names]], columns=feature_names)


def _out_of_distribution(clean: dict[str, float]) -> list[dict[str, Any]]:
    ranges = training_ranges()
    flags: list[dict[str, Any]] = []
    for field, (column, _, _) in FEATURE_SPEC.items():
        observed = ranges.get(column)
        if not observed:
            continue
        low, high = observed
        value = clean[field]
        if value < low or value > high:
            flags.append(
                {
                    "field": field,
                    "value": value,
                    "observed_range": [round(low, 2), round(high, 2)],
                }
            )
    return flags


def predict(features: dict[str, Any], model_name: str | None = None) -> dict[str, Any]:
    """Return a validated, versioned prediction for one applicant."""
    name = model_name or DEFAULT_MODEL
    artifact = load_artifact(name)
    clean = validate_features(features)

    frame = build_feature_frame(clean, artifact["features"])
    scaler = artifact.get("scaler")
    model_input = scaler.transform(frame) if scaler is not None else frame

    raw = float(np.asarray(artifact["model"].predict(model_input)).ravel()[0])
    probability = float(min(1.0, max(0.0, raw)))

    rmse = float(artifact["metrics"].get("rmse") or 0.0)
    half_width = _Z80 * rmse if rmse > 0 else None
    interval = None
    if half_width is not None:
        interval = [round(max(0.0, probability - half_width), 4), round(min(1.0, probability + half_width), 4)]

    ood = _out_of_distribution(clean)

    return {
        "model_name": name,
        "model_version": artifact["model_version"],
        "raw_output": round(raw, 4),
        "admission_probability": round(probability, 4),
        "clipped": raw != probability,
        "uncertainty": {
            "method": "held-out test RMSE, 80% interval",
            "rmse": round(rmse, 4) if rmse else None,
            "interval_80": interval,
        },
        "out_of_distribution": ood,
        "metrics": {
            "r2": artifact["metrics"].get("r2"),
            "mae": artifact["metrics"].get("mae"),
            "rmse": artifact["metrics"].get("rmse"),
        },
        "features": clean,
        "disclaimer": (
            "This is an estimated probability derived from historical admissions data. "
            "It is not a guarantee of admission and is advisory only; final decisions "
            "follow institutional rules and authorised human review."
        ),
    }


def predict_admission_score(features: dict, model_name: str = DEFAULT_MODEL) -> dict:
    """Backwards-compatible wrapper used by existing callers/tests."""
    result = predict(features, model_name)
    return {
        "model_name": result["model_name"],
        "model_version": result["model_version"],
        "estimated_admission_score": result["admission_probability"],
        "task": "regression",
        "uncertainty": result["uncertainty"],
        "out_of_distribution": result["out_of_distribution"],
        "disclaimer": result["disclaimer"],
    }
