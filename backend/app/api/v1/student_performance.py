from fastapi import APIRouter, Depends
from app.db.database import get_db
from sqlalchemy.orm import Session
from datetime import datetime
import sys, os, joblib, pandas as pd, numpy as np
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))))
from ml.config import MODEL_DIR

router = APIRouter()

@router.post("/predict")
def predict_performance(data: dict, db: Session = Depends(get_db)):
    model = joblib.load(f"{MODEL_DIR}/student_random_forest_regressor.joblib")
    X = pd.DataFrame([data])
    pred = float(model.predict(X)[0])
    return {
        "predicted_final_grade": round(pred, 2),
        "pass_probability": "N/A",
        "model": "random_forest_regressor",
        "disclaimer": "Estimate based on historical student data. Not a guaranteed outcome.",
        "timestamp": datetime.utcnow().isoformat(),
    }