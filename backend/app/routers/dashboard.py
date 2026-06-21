"""
app/routers/dashboard.py
========================
MVC ROLE: **CONTROLLER** (backend). Dashboard stats endpoints.
  GET /dashboard/recruiter  (recruiter)   — Sprint 11
  GET /dashboard/candidate  (candidate)   — Sprint 12
"""

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.deps import require_role
from app.models.user import User
from app.schemas.dashboard import CandidateDashboardOut, RecruiterDashboardOut
from app.services import dashboard_service

router = APIRouter(prefix="/dashboard", tags=["Dashboard"])

recruiter_only = require_role("recruiter")
candidate_only = require_role("candidate")


@router.get("/recruiter", response_model=RecruiterDashboardOut)
def recruiter_dashboard(
    current_user: User = Depends(recruiter_only),
    db: Session = Depends(get_db),
):
    """Live recruiter dashboard stats (jobs, applicants, pipeline, recent)."""
    return dashboard_service.recruiter_stats(db, current_user.id)


@router.get("/candidate", response_model=CandidateDashboardOut)
def candidate_dashboard(
    current_user: User = Depends(candidate_only),
    db: Session = Depends(get_db),
):
    """Live candidate dashboard stats (applications, CV, recommendations)."""
    return dashboard_service.candidate_stats(db, current_user.id)
