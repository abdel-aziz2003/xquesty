"""
app/schemas/company.py
======================
MVC ROLE: **MODEL** (backend). Pydantic schemas — data-shape definitions that
validate company-profile data crossing the API boundary. Part of the Model layer,
kept separate from the SQLAlchemy table model.

Three shapes for one entity:
  * CompanyProfileCreate — POST input: company_name required.
  * CompanyProfileUpdate — PUT input: every field optional (partial update).
  * CompanyProfileOut    — response: includes id, recruiter_id, and timestamps.

Validation lives here so the server is the real gatekeeper, independent of the
browser-side checks (SPRINT_ARCHITECTURE.md §7).
"""

import re
import uuid
from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field, field_validator

# A URL must start with http:// or https:// (we keep it light — no full RFC parse).
URL_RE = re.compile(r"^https?://", re.IGNORECASE)

# Allowed headcount bands for company_size (a constrained label, stored as text).
COMPANY_SIZES = {"1-10", "11-50", "51-200", "201-500", "501-1000", "1000+"}


def _validate_url(value: str | None) -> str | None:
    if value in (None, ""):
        return value
    if not URL_RE.match(value):
        raise ValueError("Must be an http(s) URL (start with http:// or https://).")
    return value


def _validate_size(value: str | None) -> str | None:
    if value in (None, ""):
        return value
    if value not in COMPANY_SIZES:
        raise ValueError(f"company_size must be one of {sorted(COMPANY_SIZES)}.")
    return value


class CompanyProfileCreate(BaseModel):
    """What the client SENDS to create a company profile (POST)."""

    company_name: str = Field(min_length=1, max_length=200)
    industry: str | None = Field(default=None, max_length=100)
    website: str | None = Field(default=None, max_length=500)
    location: str | None = Field(default=None, max_length=200)
    company_size: str | None = Field(default=None, max_length=50)
    description: str | None = Field(default=None, max_length=5000)
    logo_url: str | None = Field(default=None, max_length=500)
    linkedin_url: str | None = Field(default=None, max_length=500)

    @field_validator("website", "logo_url", "linkedin_url")
    @classmethod
    def check_urls(cls, value: str | None) -> str | None:
        return _validate_url(value)

    @field_validator("company_size")
    @classmethod
    def check_size(cls, value: str | None) -> str | None:
        return _validate_size(value)


class CompanyProfileUpdate(BaseModel):
    """What the client SENDS to update a company profile (PUT) — all optional.

    Only the fields actually provided are applied (partial update). company_name
    keeps its min_length so it cannot be blanked to an empty string.
    """

    company_name: str | None = Field(default=None, min_length=1, max_length=200)
    industry: str | None = Field(default=None, max_length=100)
    website: str | None = Field(default=None, max_length=500)
    location: str | None = Field(default=None, max_length=200)
    company_size: str | None = Field(default=None, max_length=50)
    description: str | None = Field(default=None, max_length=5000)
    logo_url: str | None = Field(default=None, max_length=500)
    linkedin_url: str | None = Field(default=None, max_length=500)

    @field_validator("website", "logo_url", "linkedin_url")
    @classmethod
    def check_urls(cls, value: str | None) -> str | None:
        return _validate_url(value)

    @field_validator("company_size")
    @classmethod
    def check_size(cls, value: str | None) -> str | None:
        return _validate_size(value)


class CompanyProfileOut(BaseModel):
    """Safe public representation of a company profile (response)."""

    model_config = ConfigDict(from_attributes=True)  # build from the ORM object

    id: uuid.UUID
    recruiter_id: int
    company_name: str
    industry: str | None
    website: str | None
    location: str | None
    company_size: str | None
    description: str | None
    logo_url: str | None
    linkedin_url: str | None
    created_at: datetime
    updated_at: datetime
