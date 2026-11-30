"""Per-prediction explanations using SHAP.

The explainer is always built from the *same* artifact that serves predictions,
so an explanation can never describe a different model than the one that
produced the score. Additivity is verified before results are returned.
"""
from __future__ import annotations

import os
from functools import lru_cache
from typing import Any

import numpy as np
import pandas as pd

from ml.config import RAW_DIR
from ml.predict_regression import (
    DEFAULT_MODEL,
    FEATURE_LABELS,
    FEATURE_SPEC,
    build_feature_frame,
    load_artifact,
    validate_features,
)


class ExplanationUnavailable(RuntimeError):
    pass


@lru_cache(maxsize=4)
def _background_scaled(model_name: str) -> np.ndarray | None:
    """Sample of scaled training rows used as the SHAP background distribution."""
    artifact = load_artifact(model_name)
    path = os.path.join(RAW_DIR, "Admission_Predict_Ver1.1.csv")
    if not os.path.exists(path):
        return None
    df = pd.read_csv(path)
    df.columns = df.columns.str.strip()
    columns = artifact["features"]
    if not set(columns).issubset(df.columns):
        return None
    sample = df[columns].sample(n=min(200, len(df)), random_state=42)
    scaler = artifact.get("scaler")
    transformed = scaler.transform(sample) if scaler is not None else sample.to_numpy(dtype=float)
    return pd.DataFrame(transformed, columns=columns)


@lru_cache(maxsize=4)
def _explainer(model_name: str):
    import shap

    artifact = load_artifact(model_name)
    model = artifact["model"]
    scaler = artifact.get("scaler")

    if scaler is not None or hasattr(model, "coef_"):
        background = _background_scaled(model_name)
        if background is None:
            raise ExplanationUnavailable("Training background data unavailable for SHAP.")
        masker = shap.maskers.Independent(background, max_samples=len(background))
        return shap.LinearExplainer(model, masker), artifact

    try:
        return shap.TreeExplainer(model), artifact
    except Exception as exc:  # pragma: no cover - depends on model type
        raise ExplanationUnavailable(f"No SHAP explainer available for {type(model).__name__}: {exc}")


def _linear_contributions(artifact, frame: pd.DataFrame) -> tuple[np.ndarray, float]:
    """Exact Linear SHAP decomposition, used if the SHAP library path fails."""
    model = artifact["model"]
    scaler = artifact.get("scaler")
    x = scaler.transform(frame)[0] if scaler is not None else frame.to_numpy(dtype=float)[0]
    coef = np.asarray(model.coef_, dtype=float).ravel()
    background = _background_scaled(artifact["model_name"])
    if background is None:
        bg_mean = np.zeros_like(coef)
    else:
        bg_mean = np.asarray(background.mean(axis=0), dtype=float).ravel()
    base = float(model.intercept_ + coef @ bg_mean)
    return coef * (x - bg_mean), base


def explain(features: dict[str, Any], model_name: str | None = None) -> dict[str, Any]:
    name = model_name or DEFAULT_MODEL
    artifact = load_artifact(name)
    clean = validate_features(features)
    frame = build_feature_frame(clean, artifact["features"])
    scaler = artifact.get("scaler")
    model_input = scaler.transform(frame) if scaler is not None else frame

    method = "shap"
    try:
        explainer, artifact = _explainer(name)
        values = np.asarray(explainer.shap_values(model_input))
        values = values.reshape(-1, len(artifact["features"]))[0]
        base_value = float(np.asarray(explainer.expected_value).ravel()[0])
    except Exception:
        if not hasattr(artifact["model"], "coef_"):
            raise ExplanationUnavailable("SHAP explanation could not be produced for this model.")
        values, base_value = _linear_contributions(artifact, frame)
        method = "linear-shap (analytic)"

    raw_output = float(np.asarray(artifact["model"].predict(model_input)).ravel()[0])
    reconstructed = float(base_value + values.sum())
    additive_error = abs(reconstructed - raw_output)

    contributions = []
    for column, value in zip(artifact["features"], values):
        contributions.append(
            {
                "feature": column,
                "label": FEATURE_LABELS.get(column, column),
                "contribution": round(float(value), 4),
                "direction": "increases" if value >= 0 else "decreases",
            }
        )
    contributions.sort(key=lambda c: abs(c["contribution"]), reverse=True)

    positives = [c for c in contributions if c["contribution"] > 0][:3]
    negatives = [c for c in contributions if c["contribution"] < 0][:3]

    if positives:
        pos_text = ", ".join(f"{c['label']} (+{c['contribution']:.3f})" for c in positives)
    else:
        pos_text = "no feature raised the estimate"
    if negatives:
        neg_text = ", ".join(f"{c['label']} ({c['contribution']:.3f})" for c in negatives)
    else:
        neg_text = "no feature lowered the estimate"

    return {
        "model_name": name,
        "model_version": artifact["model_version"],
        "method": method,
        "base_value": round(base_value, 4),
        "raw_output": round(raw_output, 4),
        "additivity_verified": additive_error < 1e-5,
        "additivity_error": additive_error,
        "contributions": contributions,
        "top_positive": positives,
        "top_negative": negatives,
        "explanation": (
            f"Relative to the model's average applicant, this profile's estimate is raised by "
            f"{pos_text} and lowered by {neg_text}. These are model attributions, not causal effects."
        ),
    }


def get_feature_importance(model_name: str = DEFAULT_MODEL) -> dict[str, float]:
    """Global feature importance for the served artifact (not per-instance)."""
    artifact = load_artifact(model_name)
    model = artifact["model"]
    features = artifact["features"]
    if hasattr(model, "coef_"):
        return dict(zip(features, np.abs(np.asarray(model.coef_).ravel()).tolist()))
    if hasattr(model, "feature_importances_"):
        return dict(zip(features, np.asarray(model.feature_importances_).ravel().tolist()))
    return {}


def explain_prediction(features: dict, model_name: str = DEFAULT_MODEL) -> dict:
    """Backwards-compatible wrapper."""
    result = explain(features, model_name)
    return {
        "feature_importance": {c["feature"]: abs(c["contribution"]) for c in result["contributions"]},
        "top_factors": [(c["feature"], c["contribution"]) for c in result["contributions"][:3]],
        "explanation": result["explanation"],
        "contributions": result["contributions"],
        "method": result["method"],
        "base_value": result["base_value"],
        "additivity_verified": result["additivity_verified"],
    }
