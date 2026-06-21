"""
app/schemas/admin_matching.py
=============================
MVC ROLE: **MODEL** (backend). A matching record joined for admin inspection.
"""

import uuid
from datetime import datetime

from pydantic import BaseModel


class MatchingRecordOut(BaseModel):
    id: uuid.UUID
    candidate_id: int
    candidate_name: str | None = None
    job_id: uuid.UUID
    job_title: str | None = None
    company_id: str | None = None
    company_name: str | None = None
    recruiter_id: int | None = None
    score: float
    skills_score: float
    experience_score: float
    education_score: float
    explanation: str | None = None
    created_at: datetime
