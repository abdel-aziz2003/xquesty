"""
app/services/notification_service.py
====================================
MVC ROLE: **CONTROLLER** (backend, business logic) for notifications.

`notify()` is the fire-and-forget helper other services call after an event
(new application, status change, interview scheduled). It NEVER raises into the
caller — a notification failure must not break the primary action.
"""

import uuid

from fastapi import HTTPException
from sqlalchemy.orm import Session

from app.models.notification import Notification


def notify(db: Session, user_id: int | None, title: str, message: str, type_: str = "system") -> None:
    """Best-effort: create a notification for a user. Swallows errors."""
    if not user_id:
        return
    try:
        db.add(Notification(user_id=user_id, title=title, message=message, type=type_))
        db.commit()
    except Exception:
        db.rollback()


def list_for_user(db: Session, user_id: int) -> list[Notification]:
    return (
        db.query(Notification)
        .filter(Notification.user_id == user_id)
        .order_by(Notification.created_at.desc())
        .all()
    )


def unread_count(db: Session, user_id: int) -> int:
    return (
        db.query(Notification)
        .filter(Notification.user_id == user_id, Notification.is_read.is_(False))
        .count()
    )


def mark_read(db: Session, notification_id: uuid.UUID, user_id: int) -> Notification:
    n = db.query(Notification).filter(Notification.id == notification_id).first()
    if n is None:
        raise HTTPException(status_code=404, detail="Notification not found")
    if n.user_id != user_id:
        raise HTTPException(status_code=403, detail="Not your notification")
    n.is_read = True
    db.commit()
    db.refresh(n)
    return n


def mark_all_read(db: Session, user_id: int) -> int:
    rows = (
        db.query(Notification)
        .filter(Notification.user_id == user_id, Notification.is_read.is_(False))
        .all()
    )
    for n in rows:
        n.is_read = True
    db.commit()
    return len(rows)
