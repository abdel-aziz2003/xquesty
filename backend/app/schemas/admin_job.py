"""
app/schemas/admin_job.py
========================
MVC ROLE: **MODEL** (backend). Admin job views: detail + applicants + matching.
"""

import uuid
from datetime import datetime

from pydantic import BaseModel


class JobCompanyMini(BaseModel):
    id: str
    name: str
    industry: str | None = None
    location: str | None = None


class JobRecruiterMini(BaseModel):
    id: int
    email: str
    full_name: str | None = None


class AdminJobOut(BaseModel):
    """Row for the admin jobs table."""
    id: uuid.UUID
    title: str
    status: str
    is_active: bool
    location: str | None = None
    employment_type: str | None = None
    company_id: uuid.UUID
    company_name: str | None = None
    recruiter_id: int
    recruiter_name: str | None = None
    applicants_count: int = 0
    avg_match: float | None = None
    created_at: datetime


class AdminJobDetail(AdminJobOut):
    description: str | None = None
    experience_level: str | None = None
    salary_min: int | None = None
    salary_max: int | None = None
    required_skills: list[str] | None = None
    company: JobCompanyMini | None = None
    recruiter: JobRecruiterMini | None = None


class AdminJobUpdate(BaseModel):
    title: str | None = None
    description: str | None = None
    status: str | None = None
    is_active: bool | None = None
    location: str | None = None
    employment_type: str | None = None
    experience_level: str | None = None
    salary_min: int | None = None
    salary_max: int | None = None


class JobApplicantOut(BaseModel):
    application_id: uuid.UUID
    candidate_id: int | None = None
    candidate_profile_id: uuid.UUID | None = None
    name: str | None = None
    email: str | None = None
    status: str
    source: str
    applied_at: datetime
    match_score: float | None = None


class JobMatchingOut(BaseModel):
    candidate_id: int
    candidate_name: str | None = None
    score: float
    skills_score: float
    experience_score: float
    education_score: float
    explanation: str | None = None
