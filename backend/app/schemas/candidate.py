"""
app/schemas/candidate.py
========================
MVC ROLE: **MODEL** (backend). Pydantic schemas are data-shape definitions — they
describe and validate the structure of candidate-profile data crossing the API
boundary. Part of the Model layer, kept separate from the SQLAlchemy table model.

Three shapes for one entity:
  * CandidateProfileCreate — POST input: first_name + last_name required.
  * CandidateProfileUpdate — PUT input: every field optional (partial update).
  * CandidateProfileOut    — response: includes id, user_id, and timestamps.

Validation (taught in SPRINT_ARCHITECTURE.md §7) lives here so the server is the
real gatekeeper, independent of the browser-side checks.
"""

import re
import uuid
from datetime import datetime

from pydantic import BaseModel, ConfigDict, EmailStr, Field, field_validator

# Phone: optional leading +, then digits/spaces/dashes/parentheses, length 7-20.
PHONE_RE = re.compile(r"^[+]?[0-9 ()\-]{7,20}$")
# Profile picture: an http(s) URL OR an app-relative upload path like /files/...
URL_RE = re.compile(r"^(https?://|/files/)", re.IGNORECASE)
# Gender drives the fallback avatar; we keep the set small and inclusive.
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


class CandidateProfileCreate(BaseModel):
    """What the client SENDS to create a profile (POST)."""

    first_name: str = Field(min_length=1, max_length=100)
    last_name: str = Field(min_length=1, max_length=100)
    phone: str | None = Field(default=None, max_length=20)
    country: str | None = Field(default=None, max_length=100)
    city: str | None = Field(default=None, max_length=100)
    headline: str | None = Field(default=None, max_length=200)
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


class CandidateProfileUpdate(BaseModel):
    """What the client SENDS to update a profile (PUT) — all fields optional.

    Only the fields actually provided are applied (partial update). Required
    fields keep their min_length so they cannot be blanked out to empty strings.
    """

    first_name: str | None = Field(default=None, min_length=1, max_length=100)
    last_name: str | None = Field(default=None, min_length=1, max_length=100)
    phone: str | None = Field(default=None, max_length=20)
    country: str | None = Field(default=None, max_length=100)
    city: str | None = Field(default=None, max_length=100)
    headline: str | None = Field(default=None, max_length=200)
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


class CandidateProfileOut(BaseModel):
    """Safe public representation of a candidate profile (response)."""

    model_config = ConfigDict(from_attributes=True)  # build from the ORM object

    id: uuid.UUID
    user_id: int
    first_name: str
    last_name: str
    phone: str | None
    country: str | None
    city: str | None
    headline: str | None
    bio: str | None
    profile_picture_url: str | None
    gender: str | None
    created_at: datetime
    updated_at: datetime


# ---------------------------------------------------------------------------
# Sprint 12 — Candidate Dashboard & Settings upgrade
# ---------------------------------------------------------------------------
# The settings page edits the candidate's identity across TWO tables: the
# profile (candidate_profiles) and the account (users). The schemas below shape
# those self-service calls (GET/PUT /candidate/me, email/password change) and
# the recommended-jobs / job-details responses.


class CandidateMeOut(BaseModel):
    """Combined account + profile view powering the candidate settings page.

    `profile_*` fields are None until the candidate has created a profile.
    `avatar_url` is the RESOLVED image to show: the uploaded picture if present,
    otherwise a gender-based fallback avatar path the frontend can also derive.
    """

    # Account (users table)
    user_id: int
    email: EmailStr
    role: str
    # Profile (candidate_profiles table) — may be absent
    profile_id: uuid.UUID | None = None
    first_name: str | None = None
    last_name: str | None = None
    full_name: str | None = None
    phone: str | None = None
    country: str | None = None
    city: str | None = None
    headline: str | None = None
    bio: str | None = None
    gender: str | None = None
    profile_picture_url: str | None = None
    avatar_url: str | None = None


class CandidateMeUpdate(BaseModel):
    """Profile fields the settings 'My Profile' tab can change (partial PUT).

    PUT /candidate/me is an UPSERT: it creates the profile if none exists yet, so
    a brand-new candidate can fill the settings form without a separate POST.
    first_name/last_name are required to CREATE but optional to UPDATE.
    """

    first_name: str | None = Field(default=None, min_length=1, max_length=100)
    last_name: str | None = Field(default=None, min_length=1, max_length=100)
    phone: str | None = Field(default=None, max_length=20)
    country: str | None = Field(default=None, max_length=100)
    city: str | None = Field(default=None, max_length=100)
    headline: str | None = Field(default=None, max_length=200)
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


class CandidateJobOut(BaseModel):
    """A job offer enriched for the candidate: company info + live match score."""

    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    title: str
    description: str | None
    location: str | None
    employment_type: str | None
    experience_level: str | None
    salary_min: int | None
    salary_max: int | None
    required_skills: list[str] | None
    status: str
    created_at: datetime
    # Company (joined from company_profiles)
    company_id: uuid.UUID
    company_name: str | None = None
    company_logo_url: str | None = None
    company_website: str | None = None
    company_location: str | None = None
    company_description: str | None = None
    # Candidate-specific match info (computed live from the candidate's latest CV)
    match_score: float | None = None
    skills_score: float | None = None
    matched_skills: list[str] = Field(default_factory=list)
    match_explanation: str | None = None
    already_applied: bool = False


class RecommendedJobsPage(BaseModel):
    """A paginated page of recommended jobs for the candidate."""

    items: list[CandidateJobOut]
    total: int
    page: int
    limit: int
    pages: int
