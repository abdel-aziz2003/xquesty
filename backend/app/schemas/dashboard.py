"""
app/schemas/dashboard.py
========================
MVC ROLE: **MODEL** (backend). Response schemas for the dashboard stats endpoints
(recruiter in Sprint 11, candidate in Sprint 12).
"""

from datetime import datetime

from pydantic import BaseModel


class PipelineStage(BaseModel):
    stage: str
    count: int


class RecentApplicationItem(BaseModel):
    id: str
    applicant: str | None = None
    role: str | None = None
    status: str
    created_at: datetime | None = None


class RecruiterDashboardOut(BaseModel):
    active_jobs: int
    total_jobs: int
    total_applicants: int
    new_applications: int
    shortlisted: int
    positions_filled: int
    has_company: bool
    pipeline: list[PipelineStage]
    recent_applications: list[RecentApplicationItem]


class CandidateDashboardOut(BaseModel):
    total_applications: int
    in_review: int
    interviews: int
    offers: int
    cv_count: int
    profile_complete: bool
    recommendation_count: int
    top_match_score: float | None = None
    recent_applications: list[RecentApplicationItem]
