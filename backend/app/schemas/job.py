"""
app/schemas/job.py
==================
MVC ROLE: **MODEL** (backend). Pydantic schemas validating job-offer data across
the API boundary. Three shapes: Create (title required), Update (all optional,
partial PUT), Out (response incl. id/company_id/recruiter_id/timestamps).

Validation here is the server-side source of truth (SPRINT_ARCHITECTURE.md §7).
"""

import uuid
from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field, field_validator

EMPLOYMENT_TYPES = {"Full-time", "Part-time", "Contract", "Internship"}
EXPERIENCE_LEVELS = {"Junior", "Mid", "Senior", "Lead"}
STATUSES = {"draft", "open", "closed", "archived"}


def _in(value, allowed, name):
    if value in (None, ""):
        return value
    if value not in allowed:
        raise ValueError(f"{name} must be one of {sorted(allowed)}.")
    return value


class JobOfferCreate(BaseModel):
    """What the client SENDS to create a job offer (POST)."""

    title: str = Field(min_length=1, max_length=200)
    description: str | None = Field(default=None, max_length=20000)
    location: str | None = Field(default=None, max_length=200)
    employment_type: str | None = Field(default=None, max_length=50)
    experience_level: str | None = Field(default=None, max_length=50)
    salary_min: int | None = Field(default=None, ge=0)
    salary_max: int | None = Field(default=None, ge=0)
    required_skills: list[str] | None = Field(default=None)
    status: str = Field(default="draft", max_length=20)

    @field_validator("employment_type")
    @classmethod
    def _emp(cls, v):
        return _in(v, EMPLOYMENT_TYPES, "employment_type")

    @field_validator("experience_level")
    @classmethod
    def _exp(cls, v):
        return _in(v, EXPERIENCE_LEVELS, "experience_level")

    @field_validator("status")
    @classmethod
    def _status(cls, v):
        return _in(v, STATUSES, "status") or "draft"


class JobOfferUpdate(BaseModel):
    """What the client SENDS to update a job offer (PUT) — all optional."""

    title: str | None = Field(default=None, min_length=1, max_length=200)
    description: str | None = Field(default=None, max_length=20000)
    location: str | None = Field(default=None, max_length=200)
    employment_type: str | None = Field(default=None, max_length=50)
    experience_level: str | None = Field(default=None, max_length=50)
    salary_min: int | None = Field(default=None, ge=0)
    salary_max: int | None = Field(default=None, ge=0)
    required_skills: list[str] | None = Field(default=None)
    status: str | None = Field(default=None, max_length=20)

    @field_validator("employment_type")
    @classmethod
    def _emp(cls, v):
        return _in(v, EMPLOYMENT_TYPES, "employment_type")

    @field_validator("experience_level")
    @classmethod
    def _exp(cls, v):
        return _in(v, EXPERIENCE_LEVELS, "experience_level")

    @field_validator("status")
    @classmethod
    def _status(cls, v):
        return _in(v, STATUSES, "status")


class JobOfferOut(BaseModel):
    """Safe public representation of a job offer (response)."""

    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    company_id: uuid.UUID
    recruiter_id: int
    title: str
    description: str | None
    location: str | None
    employment_type: str | None
    experience_level: str | None
    salary_min: int | None
    salary_max: int | None
    required_skills: list[str] | None
    status: str
    # Recruiter-management upgrade (Sprints 6/10): soft disable, archive, and the
    # auto-generated public share slug + applicant count. public_slug/
    # applicants_count are attached by the service (not stored on the row).
    is_active: bool = True
    archived_at: datetime | None = None
    public_slug: str | None = None
    applicants_count: int = 0
    created_at: datetime
    updated_at: datetime


class ApplicantOut(BaseModel):
    """An applicant on a recruiter's job — application + candidate summary + the
    live matching score. Powers the job-details applicants list (Sprint 7)."""

    application_id: uuid.UUID
    candidate_id: int | None = None
    full_name: str | None = None
    email: str | None = None
    headline: str | None = None
    location: str | None = None
    avatar_url: str | None = None
    cv_url: str | None = None
    status: str
    source: str = "platform"
    applied_at: datetime
    match_score: float | None = None
    match_explanation: str | None = None
