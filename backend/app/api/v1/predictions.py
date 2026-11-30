from datetime import datetime, timezone

from fastapi import APIRouter, Depends, Request
from sqlalchemy.orm import Session

from app.core.auth import assert_can_view, get_current_user, is_staff
from app.core.config import settings
from app.core.limiter import limiter
from app.db.database import get_db
from app.models.student import Prediction
from app.schemas.student import PredictionRequest, PredictionResponse
from ml.explainability import explain
from ml.predict_regression import predict

router = APIRouter()

DISCLAIMER = (
    "This is an advisory estimate derived from historical admissions data, not a guarantee "
    "of admission. Final decisions follow institutional rules and authorised human review."
)


@router.post("", response_model=PredictionResponse)
@limiter.limit(settings.RATE_LIMIT_WRITE)
def create_prediction(
    request: Request,
    req: PredictionRequest,
    db: Session = Depends(get_db),
    user=Depends(get_current_user),
):
    features = req.model_dump()
    result = predict(features, settings.ADMISSION_MODEL)
    explanation = explain(features, settings.ADMISSION_MODEL)

    from ml.predict_regression import FEATURE_SPEC

    importance = {}
    for contribution in explanation["contributions"]:
        field = contribution["feature"]
        if field in FEATURE_SPEC:
            importance[FEATURE_SPEC[field][0]] = abs(contribution["contribution"])

    prediction = Prediction(
        student_id=None,
        application_id=None,
        user_id=user.id,
        model_name=result["model_name"],
        model_version=result["model_version"],
        prediction_type="admission_probability",
        result={
            "model_name": result["model_name"],
            "model_version": result["model_version"],
            "admission_probability": result["admission_probability"],
            "category": (
                "Low"
                if result["admission_probability"] < settings.PREDICTION_LOW_MAX
                else "Moderate"
                if result["admission_probability"] < settings.PREDICTION_MODERATE_MAX
                else "High"
                if result["admission_probability"] < settings.PREDICTION_HIGH_MAX
                else "Very High"
            ),
            "confidence": {
                "level": 0.8,
                "interval": result["uncertainty"]["interval_80"],
                "method": result["uncertainty"]["method"],
                "reliability": "low" if result["out_of_distribution"] else "nominal",
            },
            "contributions": explanation["contributions"],
            "out_of_distribution": result["out_of_distribution"],
            "disclaimer": DISCLAIMER,
        },
    )
    db.add(prediction)
    db.commit()
    db.refresh(prediction)

    payload = prediction.result
    return PredictionResponse(
        prediction_id=prediction.id,
        model_name=payload["model_name"],
        model_version=payload["model_version"],
        admission_probability=payload["admission_probability"],
        predicted_outcome=f"Admission probability: {payload['admission_probability']:.0%}",
        category=payload["category"],
        feature_importance=importance,
        contributions=payload["contributions"],
        explanation=explanation["explanation"],
        explanation_method=explanation["method"],
        confidence=payload["confidence"],
        out_of_distribution=payload["out_of_distribution"],
        disclaimer=DISCLAIMER,
        timestamp=datetime.now(timezone.utc).isoformat(),
    )


@router.get("")
def list_predictions(db: Session = Depends(get_db), user=Depends(get_current_user)):
    query = db.query(Prediction)
    if not is_staff(user):
        query = query.filter(Prediction.user_id == user.id)
    return [
        {
            "id": p.id,
            "prediction_type": p.prediction_type,
            "model_name": p.model_name,
            "model_version": p.model_version,
            "result": p.result,
            "created_at": p.created_at.isoformat() if p.created_at else None,
        }
        for p in query.order_by(Prediction.created_at.desc()).limit(300).all()
    ]


@router.get("/{prediction_id}")
def get_prediction(prediction_id: int, db: Session = Depends(get_db), user=Depends(get_current_user)):
    prediction = db.query(Prediction).filter(Prediction.id == prediction_id).first()
    if not prediction:
        return {"error": "Not found"}
    assert_can_view(user, prediction.user_id)
    return prediction.result
