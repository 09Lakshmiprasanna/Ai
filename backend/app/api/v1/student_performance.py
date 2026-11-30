import os
from datetime import datetime, timezone
from functools import lru_cache
from typing import Any

import joblib
import pandas as pd
from fastapi import APIRouter, Depends, HTTPException

from app.core.auth import get_current_user
from app.core.config import resolve_model_dir

router = APIRouter()


@lru_cache(maxsize=1)
def _model():
    return joblib.load(os.path.join(resolve_model_dir(), "student_random_forest_regressor.joblib"))


@router.post("/predict")
def predict_performance(data: dict[str, Any], user=Depends(get_current_user)):
    """Predict a final grade from study habits using the trained UCI model.

    This is a separate model from the admission predictor. All features required
    by that model must be supplied; none are invented by the API.
    """
    model = _model()
    try:
        feature_names = list(model.feature_name())
    except AttributeError:
        feature_names = []

    missing = [name for name in feature_names if name not in data or data[name] is None]
    if missing:
        raise HTTPException(
            status_code=422,
            detail={
                "message": "This model requires the full UCI student feature set.",
                "missing_fields": missing,
            },
        )

    frame = pd.DataFrame([[data[name] for name in feature_names]], columns=feature_names)
    grade = float(model.predict(frame)[0])
    return {
        "predicted_final_grade": round(grade, 2),
        "model": "student_random_forest_regressor",
        "disclaimer": "Estimate based on historical student data, not a guaranteed outcome.",
        "timestamp": datetime.now(timezone.utc).isoformat(),
    }
