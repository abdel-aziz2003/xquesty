"""
app/schemas/interview.py
========================
MVC ROLE: **MODEL** (backend). Pydantic schemas for interviews.
"""

import uuid
from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field, field_validator

MODES = {"remote", "onsite", "phone"}
STATUSES = {"scheduled", "completed", "cancelled"}


class InterviewCreate(BaseModel):
    application_id: uuid.UUID
    scheduled_at: datetime
    mode: str | None = Field(default=None, max_length=20)
    location_or_link: str | None = Field(default=None, max_length=500)
    notes: str | None = Field(default=None, max_length=5000)

    @field_validator("mode")
    @classmethod
    def _mode(cls, v):
        if v and v not in MODES:
            raise ValueError(f"mode must be one of {sorted(MODES)}.")
        return v


class InterviewUpdate(BaseModel):
    scheduled_at: datetime | None = None
    mode: str | None = Field(default=None, max_length=20)
    location_or_link: str | None = Field(default=None, max_length=500)
    status: str | None = Field(default=None, max_length=20)
    notes: str | None = Field(default=None, max_length=5000)

    @field_validator("mode")
    @classmethod
    def _mode(cls, v):
        if v and v not in MODES:
            raise ValueError(f"mode must be one of {sorted(MODES)}.")
        return v

    @field_validator("status")
    @classmethod
    def _status(cls, v):
        if v and v not in STATUSES:
            raise ValueError(f"status must be one of {sorted(STATUSES)}.")
        return v


class InterviewOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    application_id: uuid.UUID
    scheduled_at: datetime
    mode: str | None
    location_or_link: str | None
    status: str
    notes: str | None
    created_at: datetime
    updated_at: datetime
    # Convenience fields populated by the service for display:
    candidate_label: str | None = None
    job_title: str | None = None
