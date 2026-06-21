"""
app/schemas/notification.py
===========================
MVC ROLE: **MODEL** (backend). Response schema for notifications.
"""

import uuid
from datetime import datetime

from pydantic import BaseModel, ConfigDict


class NotificationOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    user_id: int
    title: str
    message: str | None
    type: str
    is_read: bool
    created_at: datetime
