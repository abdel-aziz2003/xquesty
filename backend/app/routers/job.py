"""
app/routers/job.py
==================
MVC ROLE: **CONTROLLER** (backend). FastAPI router for job offers — receives
requests, applies auth/role guards, validates via schemas, delegates to the
service, shapes responses.

Endpoints (mounted under /jobs):
  GET    /jobs          — the current recruiter's own jobs            (recruiter)
  GET    /jobs/{id}     — a specific job                              (any authed)
  POST   /jobs          — create a job under the recruiter's company  (recruiter)
  PUT    /jobs/{id}     — update own job                              (recruiter)
  DELETE /jobs/{id}     — delete own job                              (recruiter)

Ownership is derived from the access token, never client input.
"""

import uuid

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.deps import get_current_user, require_role
from app.models.user import User
from app.schemas.job import ApplicantOut, JobOfferCreate, JobOfferOut, JobOfferUpdate
from app.schemas.matching import MatchingScoreOut
from app.services import application_service, job_service, matching_service

router = APIRouter(prefix="/jobs", tags=["Jobs"])

recruiter_only = require_role("recruiter")


@router.get("", response_model=list[JobOfferOut])
def list_my_jobs(
    current_user: User = Depends(recruiter_only),
    db: Session = Depends(get_db),
):
    """List the current recruiter's job offers."""
    return job_service.list_jobs_for_recruiter(db, current_user.id)


@router.get("/recruiter/me", response_model=list[JobOfferOut])
def list_my_jobs_alias(
    current_user: User = Depends(recruiter_only),
    db: Session = Depends(get_db),
):
    """Alias of GET /jobs — the current recruiter's own job offers."""
    return job_service.list_jobs_for_recruiter(db, current_user.id)


@router.post("", response_model=JobOfferOut, status_code=status.HTTP_201_CREATED)
def create_job(
    data: JobOfferCreate,
    current_user: User = Depends(recruiter_only),
    db: Session = Depends(get_db),
):
    """Create a job under the recruiter's company (400 if no company yet)."""
    return job_service.create_job(db, current_user.id, data)


@router.get("/{job_id}", response_model=JobOfferOut)
def get_job(
    job_id: uuid.UUID,
    current_user: User = Depends(get_current_user),  # any authenticated user
    db: Session = Depends(get_db),
):
    """Fetch a specific job (readable by any authenticated user)."""
    job = job_service.get_job_by_id(db, job_id)
    if job is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Job not found")
    return job


@router.put("/{job_id}", response_model=JobOfferOut)
def update_job(
    job_id: uuid.UUID,
    data: JobOfferUpdate,
    current_user: User = Depends(recruiter_only),
    db: Session = Depends(get_db),
):
    """Update the recruiter's own job (404 if missing, 403 if not owner)."""
    return job_service.update_job(db, job_id, current_user.id, data)


@router.delete("/{job_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_job(
    job_id: uuid.UUID,
    current_user: User = Depends(recruiter_only),
    db: Session = Depends(get_db),
):
    """Delete the recruiter's own job (404 if missing, 403 if not owner)."""
    job_service.delete_job(db, job_id, current_user.id)
    return None


@router.put("/{job_id}/disable", response_model=JobOfferOut)
def disable_job(
    job_id: uuid.UUID,
    current_user: User = Depends(recruiter_only),
    db: Session = Depends(get_db),
):
    """Disable the recruiter's own job (hidden from public/candidate views)."""
    return job_service.disable_job(db, job_id, current_user.id)


@router.put("/{job_id}/enable", response_model=JobOfferOut)
def enable_job(
    job_id: uuid.UUID,
    current_user: User = Depends(recruiter_only),
    db: Session = Depends(get_db),
):
    """Re-enable a previously disabled job."""
    return job_service.enable_job(db, job_id, current_user.id)


@router.put("/{job_id}/archive", response_model=JobOfferOut)
def archive_job(
    job_id: uuid.UUID,
    current_user: User = Depends(recruiter_only),
    db: Session = Depends(get_db),
):
    """Archive/remove the recruiter's own job (kept for history, hidden)."""
    return job_service.archive_job(db, job_id, current_user.id)


@router.get("/{job_id}/applications", response_model=list[ApplicantOut])
def job_applicants(
    job_id: uuid.UUID,
    current_user: User = Depends(recruiter_only),
    db: Session = Depends(get_db),
):
    """Applicants on a job the recruiter owns, with candidate summary + score."""
    return application_service.list_applicants_for_job(db, job_id, current_user.id)


@router.get("/{job_id}/matching", response_model=list[MatchingScoreOut])
def job_matching(
    job_id: uuid.UUID,
    current_user: User = Depends(recruiter_only),
    db: Session = Depends(get_db),
):
    """Ranked match scores for the applicants of a job the recruiter owns."""
    return matching_service.list_for_job(db, job_id, current_user.id)
