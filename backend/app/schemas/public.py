"""
app/schemas/public.py
=====================
MVC ROLE: **MODEL** (backend). Schemas for public job links + the public job
view and the anonymous application payload.
"""

import re
import uuid
from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field, field_validator

_EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


class JobLinkOut(BaseModel):
    """Returned to the recruiter when creating/fetching a job's public link."""
    model_config = ConfigDict(from_attributes=True)

    slug: str
    is_active: bool
    path: str  # e.g. /public/jobs/<slug>
    regenerated_at: datetime | None = None


class PublicJobOut(BaseModel):
    """The public, sanitized view of a job (no recruiter internals)."""
    id: uuid.UUID
    title: str
    description: str | None = None
    location: str | None = None
    employment_type: str | None = None
    experience_level: str | None = None
    salary_min: int | None = None
    salary_max: int | None = None
    required_skills: list[str] | None = None
    status: str | None = None
    is_active: bool = True
    company_name: str | None = None
    posted_at: datetime | None = None


class PublicApplicationCreate(BaseModel):
    """Anonymous application from the public page."""
    name: str = Field(min_length=1, max_length=200)
    email: str = Field(max_length=255)
    cover_letter: str | None = Field(default=None, max_length=5000)

    @field_validator("email")
    @classmethod
    def _email(cls, v):
        if not _EMAIL_RE.match(v or ""):
            raise ValueError("Invalid email address.")
        return v
