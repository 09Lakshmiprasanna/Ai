from fastapi import APIRouter
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))))
from ml.config import MODEL_DIR

router = APIRouter()


@router.get("")
def list_models():
    models = []
    for f in os.listdir(MODEL_DIR):
        if f.endswith(".joblib"):
            models.append({"name": f.replace(".joblib", ""), "file": f})
    return models


@router.get("/metrics")
def model_metrics():
    path = os.path.join(MODEL_DIR, "evaluation_results.json")
    if os.path.exists(path):
        with open(path) as f:
            return json.load(f)
    return {}