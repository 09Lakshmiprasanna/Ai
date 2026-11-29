import os
import joblib
import numpy as np
import json
from ml.config import MODEL_DIR


def get_feature_importance(model_name: str = "xgboost"):
    model_path = os.path.join(MODEL_DIR, f"{model_name}.joblib")
    if not os.path.exists(model_path):
        return {}
    artifact = joblib.load(model_path)
    model = artifact["model"]
    feature_names = artifact["features"]
    if hasattr(model, "feature_importances_"):
        return dict(zip(feature_names, model.feature_importances_.tolist()))
    elif hasattr(model, "coef_"):
        return dict(zip(feature_names, np.abs(model.coef_[0]).tolist()))
    return {}


def explain_prediction(features: dict, model_name: str = "xgboost"):
    result = get_feature_importance(model_name)
    # Sort by importance
    sorted_features = sorted(result.items(), key=lambda x: x[1], reverse=True)
    top = sorted_features[:3]
    explanation = "Top contributing factors: " + ", ".join([f"{k} ({v:.3f})" for k, v in top])
    return {
        "feature_importance": result,
        "top_factors": top,
        "explanation": explanation,
    }