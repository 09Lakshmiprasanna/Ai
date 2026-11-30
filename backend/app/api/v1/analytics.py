from fastapi import APIRouter, Depends

from app.core.auth import require_staff
from app.db.database import get_db
from app.models.student import Prediction, Student
from app.services.dashboard import dashboard

router = APIRouter()


@router.get("/overview")
def overview(db=Depends(get_db), user=Depends(require_staff)):
    stats = dashboard(db)
    return {
        "total_students": db.query(Student).count(),
        "total_predictions": db.query(Prediction).count(),
        "total_applications": stats["total_applications"],
        "system_status": "operational",
    }


@router.get("/dashboard")
def admin_dashboard(db=Depends(get_db), user=Depends(require_staff)):
    return dashboard(db)
