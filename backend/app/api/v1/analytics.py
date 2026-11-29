from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.db.database import get_db
from app.models.student import Student, Prediction

router = APIRouter()


@router.get("/overview")
def overview(db: Session = Depends(get_db)):
    total_students = db.query(Student).count()
    total_predictions = db.query(Prediction).count()
    return {
        "total_students": total_students,
        "total_predictions": total_predictions,
        "system_status": "operational",
    }