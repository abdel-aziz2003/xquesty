"""
app/schemas/recruiter.py
========================
MVC ROLE: **MODEL** (backend). Pydantic schemas — data-shape definitions that
validate recruiter-profile data crossing the API boundary. Part of the Model
layer, kept separate from the SQLAlchemy table model.

Three shapes for one entity:
  * RecruiterProfileCreate — POST input: first_name + last_name required.
  * RecruiterProfileUpdate — PUT input: every field optional (partial update).
  * RecruiterProfileOut    — response: includes id, user_id, and timestamps.

Validation lives here so the server is the real gatekeeper, independent of the
browser-side checks (SPRINT_ARCHITECTURE.md §7).
"""

import re
import uuid
from datetime import datetime

from pydantic import BaseModel, ConfigDict, EmailStr, Field, field_validator

# Phone: optional leading +, then digits/spaces/dashes/parentheses, length 7-20.
PHONE_RE = re.compile(r"^[+]?[0-9 ()\-]{7,20}$")
# Profile picture: an http(s) URL OR an app-relative upload path like /files/...
URL_RE = re.compile(r"^(https?://|/files/)", re.IGNORECASE)
# Gender drives the fallback avatar; same small inclusive set as the candidate.
GENDERS = {"male", "female", "other"}


def _validate_phone(value: str | None) -> str | None:
    if value in (None, ""):
        return value
    if not PHONE_RE.match(value):
        raise ValueError(
            "Invalid phone number. Use 7-20 digits, optionally with +, spaces, dashes or ()."
        )
    return value


def _validate_picture_url(value: str | None) -> str | None:
    if value in (None, ""):
        return value
    if not URL_RE.match(value):
        raise ValueError("profile_picture_url must be an http(s) URL or a /files/ upload path")
    return value


def _validate_gender(value: str | None) -> str | None:
    if value in (None, ""):
        return value
    low = value.strip().lower()
    if low not in GENDERS:
        raise ValueError(f"gender must be one of {sorted(GENDERS)}")
    return low


class RecruiterProfileCreate(BaseModel):
    """What the client SENDS to create a recruiter profile (POST)."""

    first_name: str = Field(min_length=1, max_length=100)
    last_name: str = Field(min_length=1, max_length=100)
    phone: str | None = Field(default=None, max_length=20)
    position: str | None = Field(default=None, max_length=150)
    department: str | None = Field(default=None, max_length=150)
    bio: str | None = Field(default=None, max_length=2000)
    profile_picture_url: str | None = Field(default=None, max_length=500)
    gender: str | None = Field(default=None, max_length=20)

    @field_validator("phone")
    @classmethod
    def check_phone(cls, value: str | None) -> str | None:
        return _validate_phone(value)

    @field_validator("profile_picture_url")
    @classmethod
    def check_url(cls, value: str | None) -> str | None:
        return _validate_picture_url(value)

    @field_validator("gender")
    @classmethod
    def check_gender(cls, value: str | None) -> str | None:
        return _validate_gender(value)


class RecruiterProfileUpdate(BaseModel):
    """What the client SENDS to update a recruiter profile (PUT) — all optional.

    Only the fields actually provided are applied (partial update). Required
    fields keep their min_length so they cannot be blanked to empty strings.
    """

    first_name: str | None = Field(default=None, min_length=1, max_length=100)
    last_name: str | None = Field(default=None, min_length=1, max_length=100)
    phone: str | None = Field(default=None, max_length=20)
    position: str | None = Field(default=None, max_length=150)
    department: str | None = Field(default=None, max_length=150)
    bio: str | None = Field(default=None, max_length=2000)
    profile_picture_url: str | None = Field(default=None, max_length=500)
    gender: str | None = Field(default=None, max_length=20)

    @field_validator("phone")
    @classmethod
    def check_phone(cls, value: str | None) -> str | None:
        return _validate_phone(value)

    @field_validator("profile_picture_url")
    @classmethod
    def check_url(cls, value: str | None) -> str | None:
        return _validate_picture_url(value)

    @field_validator("gender")
    @classmethod
    def check_gender(cls, value: str | None) -> str | None:
        return _validate_gender(value)


class RecruiterProfileOut(BaseModel):
    """Safe public representation of a recruiter profile (response)."""

    model_config = ConfigDict(from_attributes=True)  # build from the ORM object

    id: uuid.UUID
    user_id: int
    first_name: str
    last_name: str
    phone: str | None
    position: str | None
    department: str | None
    bio: str | None
    profile_picture_url: str | None = None
    gender: str | None = None
    created_at: datetime
    updated_at: datetime


# ---------------------------------------------------------------------------
# Recruiter Dashboard & Settings upgrade (Sprint 11)
# ---------------------------------------------------------------------------
# The settings page edits the recruiter identity across TWO tables: the profile
# (recruiter_profiles) and the account (users). These schemas shape the
# self-service "/recruiter/me" calls, the email/password change, and the
# recruiter's view of a candidate who applied to one of their jobs.


class RecruiterMeOut(BaseModel):
    """Combined account + profile view powering the recruiter settings page.

    `profile_*` fields are None until the recruiter has created a profile.
    `avatar_url` is the RESOLVED image to show: the uploaded picture if present,
    otherwise a gender-based fallback avatar path the frontend can also derive.
    """

    user_id: int
    email: EmailStr
    role: str
    profile_id: uuid.UUID | None = None
    first_name: str | None = None
    last_name: str | None = None
    full_name: str | None = None
    phone: str | None = None
    position: str | None = None
    department: str | None = None
    bio: str | None = None
    gender: str | None = None
    profile_picture_url: str | None = None
    avatar_url: str | None = None


class RecruiterMeUpdate(BaseModel):
    """Profile fields the settings 'My Profile' tab can change (partial PUT).

    PUT /recruiter/me is an UPSERT: it creates the profile if none exists yet.
    first_name/last_name are required to CREATE but optional to UPDATE.
    """

    first_name: str | None = Field(default=None, min_length=1, max_length=100)
    last_name: str | None = Field(default=None, min_length=1, max_length=100)
    phone: str | None = Field(default=None, max_length=20)
    position: str | None = Field(default=None, max_length=150)
    department: str | None = Field(default=None, max_length=150)
    bio: str | None = Field(default=None, max_length=2000)
    gender: str | None = Field(default=None, max_length=20)
    profile_picture_url: str | None = Field(default=None, max_length=500)

    @field_validator("phone")
    @classmethod
    def check_phone(cls, value: str | None) -> str | None:
        return _validate_phone(value)

    @field_validator("profile_picture_url")
    @classmethod
    def check_url(cls, value: str | None) -> str | None:
        return _validate_picture_url(value)

    @field_validator("gender")
    @classmethod
    def check_gender(cls, value: str | None) -> str | None:
        return _validate_gender(value)


class EmailChange(BaseModel):
    """Account tab: change the login email. Current password re-auth required."""

    new_email: EmailStr
    current_password: str = Field(min_length=1, max_length=72)


class PasswordChange(BaseModel):
    """Security tab: change the password. The new one is re-hashed server-side."""

    current_password: str = Field(min_length=1, max_length=72)
    new_password: str = Field(min_length=8, max_length=72)


class RecruiterCandidateApplication(BaseModel):
    """One application the candidate made to a job owned by this recruiter."""

    application_id: uuid.UUID
    job_id: uuid.UUID
    job_title: str
    status: str
    applied_at: datetime
    match_score: float | None = None
    match_explanation: str | None = None


class RecruiterCandidateDetailOut(BaseModel):
    """Full candidate view for a recruiter — only candidates who applied to one
    of the recruiter's own jobs (enforced server-side)."""

    candidate_id: int
    email: EmailStr | None = None
    first_name: str | None = None
    last_name: str | None = None
    full_name: str | None = None
    headline: str | None = None
    bio: str | None = None
    phone: str | None = None
    country: str | None = None
    city: str | None = None
    location: str | None = None
    avatar_url: str | None = None
    skills: list[str] = Field(default_factory=list)
    experience: list = Field(default_factory=list)
    cv_url: str | None = None
    applications: list[RecruiterCandidateApplication] = Field(default_factory=list)
