"""
app/schemas/application.py
==========================
MVC ROLE: **MODEL** (backend). Pydantic schemas for applications. Create (apply),
StatusUpdate (recruiter), Out (response with nested job + candidate email).
"""

import uuid
from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field, field_validator

from app.schemas.job import JobOfferOut

STATUSES = {"applied", "reviewing", "shortlisted", "rejected", "accepted"}


class ApplicationCreate(BaseModel):
    """Candidate applies to a job (POST /applications)."""
    job_offer_id: uuid.UUID
    cover_letter: str | None = Field(default=None, max_length=5000)


class ApplicationStatusUpdate(BaseModel):
    """Recruiter changes an application's status."""
    status: str

    @field_validator("status")
    @classmethod
    def _status(cls, v):
        if v not in STATUSES:
            raise ValueError(f"status must be one of {sorted(STATUSES)}.")
        return v


class ApplicationOut(BaseModel):
    """Application response. Includes the nested job and (for recruiters) the
    applicant's email, populated by the service."""

    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    candidate_id: int | None
    job_offer_id: uuid.UUID
    status: str
    cover_letter: str | None
    applicant_name: str | None = None
    applicant_email: str | None = None
    source: str = "platform"
    created_at: datetime
    updated_at: datetime
    job: JobOfferOut | None = None
    candidate_email: str | None = None
