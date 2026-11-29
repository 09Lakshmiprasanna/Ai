from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from datetime import datetime
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))))
from ml.predict import predict_admission
from ml.explainability import explain_prediction
from app.db.database import get_db
from app.models.student import Prediction
from app.schemas.student import PredictionRequest, PredictionResponse

router = APIRouter()


@router.post("", response_model=PredictionResponse)
def create_prediction(req: PredictionRequest, db: Session = Depends(get_db)):
    features = req.model_dump()
    result = predict_admission(features, "xgboost")
    explanation = explain_prediction(features, "xgboost")

    pred = Prediction(
        student_id=None,
        model_name="xgboost",
        prediction_type="admission",
        result=result,
    )
    db.add(pred)
    db.commit()
    db.refresh(pred)

    return PredictionResponse(
        prediction_id=pred.id,
        model_name=result["model_name"],
        admission_probability=result["admission_probability"],
        predicted_outcome=result["predicted_outcome"],
        feature_importance=explanation["feature_importance"],
        explanation=explanation["explanation"],
        disclaimer="This prediction is an estimate based on historical data. It is not a guaranteed admission decision. Human review is required for all consequential decisions.",
        timestamp=datetime.utcnow().isoformat(),
    )


@router.get("/{prediction_id}")
def get_prediction(prediction_id: int, db: Session = Depends(get_db)):
    pred = db.query(Prediction).filter(Prediction.id == prediction_id).first()
    if not pred:
        return {"error": "Not found"}
    return pred.result