"""
app/services/interview_service.py
=================================
MVC ROLE: **CONTROLLER** (backend, business logic) for interviews. Recruiters
schedule/manage interviews on applications to their own jobs; candidates can view
interviews on their own applications.
"""

import uuid

from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.models.application import Application
from app.models.interview import Interview
from app.models.user import User
from app.schemas.interview import InterviewCreate, InterviewUpdate


def _label(iv: Interview) -> Interview:
    """Attach candidate label + job title for display."""
    try:
        app = iv.application
        iv.job_title = app.job.title if app and app.job else None
        if app and app.candidate:
            iv.candidate_label = app.candidate.email
        else:
            iv.candidate_label = app.applicant_email if app else None
    except Exception:
        iv.job_title = None
        iv.candidate_label = None
    return iv


def _recruiter_owns_app(db: Session, app: Application, recruiter_id: int) -> bool:
    return bool(app and app.job and app.job.recruiter_id == recruiter_id)


def create_interview(db: Session, recruiter_id: int, data: InterviewCreate) -> Interview:
    app = db.query(Application).filter(Application.id == data.application_id).first()
    if app is None:
        raise HTTPException(status_code=404, detail="Application not found")
    if not _recruiter_owns_app(db, app, recruiter_id):
        raise HTTPException(status_code=403, detail="Not your application")
    iv = Interview(
        application_id=data.application_id,
        scheduled_at=data.scheduled_at,
        mode=data.mode,
        location_or_link=data.location_or_link,
        notes=data.notes,
        status="scheduled",
    )
    db.add(iv)
    db.commit()
    db.refresh(iv)
    # Notify the candidate that an interview was scheduled (Sprint 14).
    from app.services import notification_service
    notification_service.notify(
        db, app.candidate_id, "Interview scheduled",
        f"An interview was scheduled for {app.job.title if app.job else 'your application'}.",
        "interview",
    )
    return _label(iv)


def list_for_user(db: Session, user: User) -> list[Interview]:
    q = db.query(Interview).join(Application, Interview.application_id == Application.id)
    if user.role == "candidate":
        q = q.filter(Application.candidate_id == user.id)
    else:  # recruiter: interviews on the recruiter's jobs
        from app.models.job import JobOffer
        q = q.join(JobOffer, Application.job_offer_id == JobOffer.id).filter(
            JobOffer.recruiter_id == user.id
        )
    rows = q.order_by(Interview.scheduled_at.asc()).all()
    return [_label(r) for r in rows]


def list_for_application(db: Session, application_id: uuid.UUID, user: User) -> list[Interview]:
    app = db.query(Application).filter(Application.id == application_id).first()
    if app is None:
        raise HTTPException(status_code=404, detail="Application not found")
    allowed = (user.role == "candidate" and app.candidate_id == user.id) or (
        user.role == "recruiter" and _recruiter_owns_app(db, app, user.id)
    )
    if not allowed:
        raise HTTPException(status_code=403, detail="Not allowed")
    rows = (
        db.query(Interview)
        .filter(Interview.application_id == application_id)
        .order_by(Interview.scheduled_at.asc())
        .all()
    )
    return [_label(r) for r in rows]


def update_interview(db: Session, interview_id: uuid.UUID, recruiter_id: int, data: InterviewUpdate) -> Interview:
    iv = db.query(Interview).filter(Interview.id == interview_id).first()
    if iv is None:
        raise HTTPException(status_code=404, detail="Interview not found")
    if not _recruiter_owns_app(db, iv.application, recruiter_id):
        raise HTTPException(status_code=403, detail="Not your interview")
    for field, value in data.model_dump(exclude_unset=True).items():
        setattr(iv, field, value)
    db.commit()
    db.refresh(iv)
    return _label(iv)
