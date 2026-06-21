"""
app/routers/notification.py
===========================
MVC ROLE: **CONTROLLER** (backend). FastAPI router for notifications (any role).
  GET /notifications                list my notifications
  GET /notifications/unread-count   my unread count (for the bell badge)
  PUT /notifications/{id}/read      mark one read
  PUT /notifications/read-all       mark all read
"""

import uuid

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.deps import get_current_user
from app.models.user import User
from app.schemas.notification import NotificationOut
from app.services import notification_service

router = APIRouter(prefix="/notifications", tags=["Notifications"])


@router.get("", response_model=list[NotificationOut])
def my_notifications(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """List the current user's notifications (newest first)."""
    return notification_service.list_for_user(db, current_user.id)


@router.get("/unread-count")
def unread_count(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Unread notification count for the bell badge."""
    return {"unread": notification_service.unread_count(db, current_user.id)}


@router.put("/{notification_id}/read", response_model=NotificationOut)
def mark_read(
    notification_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Mark one notification as read (owner only)."""
    return notification_service.mark_read(db, notification_id, current_user.id)


@router.put("/read-all")
def mark_all_read(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Mark all of the current user's notifications as read."""
    return {"updated": notification_service.mark_all_read(db, current_user.id)}
