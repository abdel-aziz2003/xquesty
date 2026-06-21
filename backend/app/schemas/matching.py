"""
app/schemas/matching.py
=======================
MVC ROLE: **MODEL** (backend). Response schema for a matching score, with nested
job (for candidate recommendations) and candidate_email (for the recruiter view).
"""

import uuid
from datetime import datetime

from pydantic import BaseModel, ConfigDict

from app.schemas.job import JobOfferOut


class MatchingScoreOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    candidate_id: int
    job_offer_id: uuid.UUID
    score: float
    skills_score: float
    experience_score: float
    education_score: float
    explanation: str | None
    created_at: datetime
    updated_at: datetime
    job: JobOfferOut | None = None
    candidate_email: str | None = None
