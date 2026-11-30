"""Persistent notifications plus real-time delivery."""
from __future__ import annotations

from typing import Any

from sqlalchemy.orm import Session

from app.core.config import STAFF_ROLES
from app.models.communication import Notification
from app.models.user import User
from app.services.realtime import manager


def create(db: Session, user_id: int, application_id: int | None, kind: str, title: str, message: str) -> Notification:
    notification = Notification(
        user_id=user_id,
        application_id=application_id,
        type=kind,
        title=title,
        message=message,
    )
    db.add(notification)
    return notification


async def notify_user(
    db: Session,
    user_id: int,
    application_id: int | None,
    kind: str,
    title: str,
    message: str,
) -> Notification:
    notification = create(db, user_id, application_id, kind, title, message)
    db.flush()
    await manager.publish(
        {
            "type": kind,
            "title": title,
            "message": message,
            "application_id": application_id,
            "notification_id": notification.id,
        },
        [f"user:{user_id}"],
    )
    return notification


async def notify_admins(
    db: Session,
    application_id: int | None,
    kind: str,
    title: str,
    message: str,
    application_code: str | None = None,
) -> None:
    staff = db.query(User).filter(User.role.in_(tuple(STAFF_ROLES))).all()
    for user in staff:
        create(db, user.id, application_id, kind, title, message)
    db.flush()
    await manager.publish(
        {
            "type": kind,
            "title": title,
            "message": message,
            "application_id": application_id,
            "application_code": application_code,
        },
        ["role:admin"],
    )


def to_dict(notification: Notification) -> dict[str, Any]:
    return {
        "id": notification.id,
        "type": notification.type,
        "title": notification.title,
        "message": notification.message,
        "application_id": notification.application_id,
        "is_read": bool(notification.is_read),
        "created_at": notification.created_at.isoformat() if notification.created_at else None,
    }
