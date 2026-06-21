"""
app/routers/matching.py
=======================
MVC ROLE: **CONTROLLER** (backend). FastAPI router for the matching engine.
  POST /matching/recalculate/job/{job_id}  recruiter  recompute applicant scores
  GET  /matching/job/{job_id}              recruiter  scores for an owned job (desc)
  GET  /matching/candidate/me              candidate  my match scores (desc)
"""

import uuid

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.deps import require_role
from app.models.user import User
from app.schemas.matching import MatchingScoreOut
from app.services import matching_service

router = APIRouter(prefix="/matching", tags=["Matching"])

recruiter_only = require_role("recruiter")
candidate_only = require_role("candidate")


@router.post("/recalculate/job/{job_id}", response_model=list[MatchingScoreOut])
def recalculate_for_job(
    job_id: uuid.UUID,
    current_user: User = Depends(recruiter_only),
    db: Session = Depends(get_db),
):
    """Recompute match scores for every applicant of a job the recruiter owns."""
    return matching_service.recalc_for_job(db, job_id, current_user.id)


@router.get("/job/{job_id}", response_model=list[MatchingScoreOut])
def scores_for_job(
    job_id: uuid.UUID,
    current_user: User = Depends(recruiter_only),
    db: Session = Depends(get_db),
):
    """Ranked match scores for a job the recruiter owns."""
    return matching_service.list_for_job(db, job_id, current_user.id)


@router.get("/candidate/me", response_model=list[MatchingScoreOut])
def my_matches(
    current_user: User = Depends(candidate_only),
    db: Session = Depends(get_db),
):
    """The current candidate's match scores across jobs (recommendations)."""
    return matching_service.list_for_candidate(db, current_user.id)
