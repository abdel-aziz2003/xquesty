"""
app/routers/interview.py
========================
MVC ROLE: **CONTROLLER** (backend). FastAPI router for interviews.
  POST /interviews                          recruiter   schedule for an application
  GET  /interviews/me                       any authed  my interviews (role-aware)
  GET  /interviews/application/{app_id}     any authed  interviews for an application
  PUT  /interviews/{id}                     recruiter   reschedule / status / notes
"""

import uuid

from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.deps import get_current_user, require_role
from app.models.user import User
from app.schemas.interview import InterviewCreate, InterviewOut, InterviewUpdate
from app.services import interview_service

router = APIRouter(prefix="/interviews", tags=["Interviews"])

recruiter_only = require_role("recruiter")


@router.post("", response_model=InterviewOut, status_code=status.HTTP_201_CREATED)
def schedule_interview(
    data: InterviewCreate,
    current_user: User = Depends(recruiter_only),
    db: Session = Depends(get_db),
):
    """Schedule an interview on an application to one of the recruiter's jobs."""
    return interview_service.create_interview(db, current_user.id, data)


@router.get("/me", response_model=list[InterviewOut])
def my_interviews(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """My interviews: a candidate's own, or a recruiter's across their jobs."""
    return interview_service.list_for_user(db, current_user)


@router.get("/application/{application_id}", response_model=list[InterviewOut])
def interviews_for_application(
    application_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Interviews for an application (owner candidate or owning recruiter)."""
    return interview_service.list_for_application(db, application_id, current_user)


@router.put("/{interview_id}", response_model=InterviewOut)
def update_interview(
    interview_id: uuid.UUID,
    data: InterviewUpdate,
    current_user: User = Depends(recruiter_only),
    db: Session = Depends(get_db),
):
    """Reschedule / change status / edit notes (owning recruiter)."""
    return interview_service.update_interview(db, interview_id, current_user.id, data)
