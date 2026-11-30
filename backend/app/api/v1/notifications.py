from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.auth import assert_can_view, get_current_user
from app.db.database import get_db
from app.models.communication import Notification
from app.services.notifications import to_dict

router = APIRouter()


@router.get("")
def list_notifications(
    unread_only: bool = False,
    db: Session = Depends(get_db),
    user=Depends(get_current_user),
):
    query = db.query(Notification).filter(Notification.user_id == user.id)
    if unread_only:
        query = query.filter(Notification.is_read.is_(False))
    rows = query.order_by(Notification.created_at.desc()).limit(200).all()
    return [to_dict(row) for row in rows]


@router.get("/unread-count")
def unread_count(db: Session = Depends(get_db), user=Depends(get_current_user)):
    count = (
        db.query(Notification)
        .filter(Notification.user_id == user.id)
        .filter(Notification.is_read.is_(False))
        .count()
    )
    return {"unread": count}


@router.post("/read-all")
def mark_all_read(db: Session = Depends(get_db), user=Depends(get_current_user)):
    rows = (
        db.query(Notification)
        .filter(Notification.user_id == user.id)
        .filter(Notification.is_read.is_(False))
        .all()
    )
    for row in rows:
        row.is_read = True
    db.commit()
    return {"updated": len(rows)}


@router.post("/{notification_id}/read")
def mark_read(notification_id: int, db: Session = Depends(get_db), user=Depends(get_current_user)):
    notification = db.query(Notification).filter(Notification.id == notification_id).first()
    if not notification:
        return {"error": "Not found"}
    assert_can_view(user, notification.user_id)
    notification.is_read = True
    db.commit()
    return to_dict(notification)
