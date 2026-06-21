"""
app/schemas/admin_company.py
============================
MVC ROLE: **MODEL** (backend). Admin company views: row + detail.
"""

from datetime import datetime

from pydantic import BaseModel


class CompanyAdminOut(BaseModel):
    id: str
    company_name: str
    industry: str | None = None
    website: str | None = None
    location: str | None = None
    logo_url: str | None = None
    recruiter_id: int
    owner_name: str | None = None
    owner_email: str | None = None
    jobs_count: int = 0
    applicants_count: int = 0
    created_at: datetime


class CompanyAdminDetail(CompanyAdminOut):
    description: str | None = None
    company_size: str | None = None
    linkedin_url: str | None = None


class CompanyAdminUpdate(BaseModel):
    company_name: str | None = None
    industry: str | None = None
    website: str | None = None
    location: str | None = None
    company_size: str | None = None
    description: str | None = None
    linkedin_url: str | None = None
