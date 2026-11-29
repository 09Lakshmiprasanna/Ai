import os
import joblib
import numpy as np
import json
from ml.config import MODEL_DIR


def predict_admission(features: dict, model_name: str = "xgboost"):
    model_path = os.path.join(MODEL_DIR, f"{model_name}.joblib")
    if not os.path.exists(model_path):
        raise FileNotFoundError(f"Model {model_name} not found. Train models first.")

    artifact = joblib.load(model_path)
    model = artifact["model"]
    scaler = artifact["scaler"]
    feature_names = artifact["features"]

    feature_map = {
        "gre_score": "GRE Score",
        "toefl_score": "TOEFL Score",
        "university_rating": "University Rating",
        "sop": "SOP",
        "lor": "LOR",
        "cgpa": "CGPA",
        "research": "Research",
    }
    X = np.array([[features.get(feature_map.get(f, f), features.get(f)) for f in feature_names]])
    if scaler is not None:
        X = scaler.transform(X)

    proba = float(model.predict_proba(X)[0, 1])
    prediction = "Admitted" if proba >= 0.7 else "Not Admitted"

    # Feature importance
    if hasattr(model, "feature_importances_"):
        importance = dict(zip(feature_names, model.feature_importances_.tolist()))
    elif hasattr(model, "coef_"):
        importance = dict(zip(feature_names, np.abs(model.coef_[0]).tolist()))
    else:
        importance = {}

    return {
        "model_name": model_name,
        "admission_probability": round(proba, 4),
        "predicted_outcome": prediction,
        "feature_importance": importance,
    }