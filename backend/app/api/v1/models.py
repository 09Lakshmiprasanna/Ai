import json
import os

from fastapi import APIRouter, Depends

from app.core.auth import get_current_user
from app.core.config import resolve_model_dir, settings
from ml.predict_regression import load_artifact

router = APIRouter()


@router.get("")
def list_models(user=Depends(get_current_user)):
    directory = resolve_model_dir()
    models = []
    for filename in sorted(os.listdir(directory)):
        if filename.endswith(".joblib"):
            artifact = None
            if filename == f"reg_{settings.ADMISSION_MODEL}.joblib":
                loaded = load_artifact(settings.ADMISSION_MODEL)
                artifact = {
                    "model_name": loaded["model_name"],
                    "model_version": loaded["model_version"],
                    "features": loaded["features"],
                    "served": True,
                }
            models.append(
                {
                    "name": filename.replace(".joblib", ""),
                    "file": filename,
                    "artifact": artifact,
                }
            )
    return models


@router.get("/metrics")
def model_metrics(user=Depends(get_current_user)):
    path = os.path.join(resolve_model_dir(), "regression_results.json")
    if not os.path.exists(path):
        return {}
    with open(path) as handle:
        metrics = json.load(handle)
    return {
        "models": metrics,
        "served_model": settings.ADMISSION_MODEL,
        "selection_basis": "Best held-out R2 and lowest MAE in this repository's training run",
    }
