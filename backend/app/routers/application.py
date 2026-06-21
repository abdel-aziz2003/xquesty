"""
app/routers/application.py
==========================
MVC ROLE: **CONTROLLER** (backend). FastAPI router for applications.

Candidate (role candidate):
  POST   /applications            apply to a job
  GET    /applications/me         the candidate's own applications
  DELETE /applications/{id}       withdraw own application
Recruiter (role recruiter):
  GET    /applications/job/{job_id}   applicants for a job the recruiter owns
  PUT    /applications/{id}/status    change an application's status
"""

import uuid

from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.deps import require_role
from app.models.user import User
from app.schemas.application import (
    ApplicationCreate,
    ApplicationOut,
    ApplicationStatusUpdate,
)
from app.services import application_service

router = APIRouter(prefix="/applications", tags=["Applications"])

candidate_only = require_role("candidate")
recruiter_only = require_role("recruiter")


@router.post("", response_model=ApplicationOut, status_code=status.HTTP_201_CREATED)
def apply(
    data: ApplicationCreate,
    current_user: User = Depends(candidate_only),
    db: Session = Depends(get_db),
):
    """Candidate applies to a job (409 if already applied, 404 if job missing)."""
    return application_service.apply(db, current_user.id, data)


@router.get("/me", response_model=list[ApplicationOut])
def my_applications(
    current_user: User = Depends(candidate_only),
    db: Session = Depends(get_db),
):
    """The current candidate's applications (with nested job)."""
    return application_service.list_for_candidate(db, current_user.id)


@router.delete("/{application_id}", status_code=status.HTTP_204_NO_CONTENT)
def withdraw(
    application_id: uuid.UUID,
    current_user: User = Depends(candidate_only),
    db: Session = Depends(get_db),
):
    """Withdraw the candidate's own application."""
    application_service.withdraw(db, application_id, current_user.id)
    return None


@router.get("/job/{job_id}", response_model=list[ApplicationOut])
def applicants_for_job(
    job_id: uuid.UUID,
    current_user: User = Depends(recruiter_only),
    db: Session = Depends(get_db),
):
    """Applicants for a job the recruiter owns (403 otherwise)."""
    return application_service.list_for_job(db, job_id, current_user.id)


@router.put("/{application_id}/status", response_model=ApplicationOut)
def update_status(
    application_id: uuid.UUID,
    data: ApplicationStatusUpdate,
    current_user: User = Depends(recruiter_only),
    db: Session = Depends(get_db),
):
    """Recruiter changes the status of an application on their job."""
    return application_service.update_status(db, application_id, current_user.id, data.status)
