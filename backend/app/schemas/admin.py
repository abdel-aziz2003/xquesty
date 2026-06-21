"""
app/schemas/admin.py
====================
MVC ROLE: **MODEL** (backend). Response schemas for the admin panel.
"""

from datetime import datetime

from pydantic import BaseModel, ConfigDict


class AdminStatsOut(BaseModel):
    total_users: int
    candidates: int
    recruiters: int
    admins: int
    companies: int
    jobs: int
    open_jobs: int
    applications: int
    interviews: int


class UserAdminOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    email: str
    role: str
    is_active: bool
    created_at: datetime


class UserStatusUpdate(BaseModel):
    is_active: bool


class CompanyAdminOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    company_name: str
    industry: str | None = None
    location: str | None = None
    recruiter_id: int
