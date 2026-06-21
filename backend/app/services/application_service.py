"""
app/services/application_service.py
===================================
MVC ROLE: **CONTROLLER** (backend, business logic) for applications: apply
(409 if duplicate, 404 if job missing), list for candidate, withdraw (ownership),
list for a job (recruiter must own the job), update status (recruiter ownership).
"""

import uuid

from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.models.application import Application
from app.models.candidate import CandidateProfile
from app.models.cv import CV
from app.models.job import JobOffer
from app.models.matching import MatchingScore
from app.schemas.application import ApplicationCreate


def _attach_email(app: Application) -> Application:
    """Expose the applicant's email for response serialization (recruiter view).
    Logged-in candidates resolve via the user; public applicants use applicant_email."""
    try:
        app.candidate_email = (app.candidate.email if app.candidate else None) or app.applicant_email
    except Exception:
        app.candidate_email = app.applicant_email
    return app


def apply(db: Session, candidate_id: int, data: ApplicationCreate) -> Application:
    job = db.query(JobOffer).filter(JobOffer.id == data.job_offer_id).first()
    if job is None:
        raise HTTPException(status_code=404, detail="Job not found")
    existing = (
        db.query(Application)
        .filter(
            Application.candidate_id == candidate_id,
            Application.job_offer_id == data.job_offer_id,
        )
        .first()
    )
    if existing:
        raise HTTPException(status_code=409, detail="You already applied to this job.")
    app = Application(
        candidate_id=candidate_id,
        job_offer_id=data.job_offer_id,
        cover_letter=data.cover_letter,
        status="applied",
    )
    db.add(app)
    db.commit()
    db.refresh(app)
    # Notify the recruiter who owns the job (Sprint 14).
    from app.services import notification_service
    notification_service.notify(
        db, job.recruiter_id, "New application",
        f"A candidate applied to {job.title}.", "application",
    )
    return _attach_email(app)


def list_for_candidate(db: Session, candidate_id: int) -> list[Application]:
    apps = (
        db.query(Application)
        .filter(Application.candidate_id == candidate_id)
        .order_by(Application.created_at.desc())
        .all()
    )
    return [_attach_email(a) for a in apps]


def withdraw(db: Session, app_id: uuid.UUID, candidate_id: int) -> None:
    app = db.query(Application).filter(Application.id == app_id).first()
    if app is None:
        raise HTTPException(status_code=404, detail="Application not found")
    if app.candidate_id != candidate_id:
        raise HTTPException(status_code=403, detail="Not your application")
    db.delete(app)
    db.commit()


def list_for_job(db: Session, job_id: uuid.UUID, recruiter_id: int) -> list[Application]:
    job = db.query(JobOffer).filter(JobOffer.id == job_id).first()
    if job is None:
        raise HTTPException(status_code=404, detail="Job not found")
    if job.recruiter_id != recruiter_id:
        raise HTTPException(status_code=403, detail="Not your job")
    apps = (
        db.query(Application)
        .filter(Application.job_offer_id == job_id)
        .order_by(Application.created_at.desc())
        .all()
    )
    return [_attach_email(a) for a in apps]


def list_applicants_for_job(db: Session, job_id: uuid.UUID, recruiter_id: int) -> list[dict]:
    """Enriched applicants for a recruiter's job: application + candidate profile
    summary + the live matching score. Ranked by match score (desc), then date."""
    job = db.query(JobOffer).filter(JobOffer.id == job_id).first()
    if job is None:
        raise HTTPException(status_code=404, detail="Job not found")
    if job.recruiter_id != recruiter_id:
        raise HTTPException(status_code=403, detail="Not your job")

    apps = (
        db.query(Application)
        .filter(Application.job_offer_id == job_id)
        .order_by(Application.created_at.desc())
        .all()
    )
    # Match scores for this job, keyed by candidate id.
    scores = {
        m.candidate_id: m
        for m in db.query(MatchingScore)
        .filter(MatchingScore.job_offer_id == job_id)
        .all()
    }

    from app.services import candidate_service

    out: list[dict] = []
    for a in apps:
        full_name = a.applicant_name
        email = a.applicant_email
        headline = location = avatar = cv_url = None
        match_score = match_explanation = None
        if a.candidate_id:
            profile = (
                db.query(CandidateProfile)
                .filter(CandidateProfile.user_id == a.candidate_id)
                .first()
            )
            if profile:
                full_name = (
                    " ".join(p for p in (profile.first_name, profile.last_name) if p).strip()
                    or full_name
                )
                headline = profile.headline
                location = ", ".join(p for p in (profile.city, profile.country) if p) or None
                avatar = profile.profile_picture_url or candidate_service.fallback_avatar(profile.gender)
            email = (a.candidate.email if a.candidate else None) or email
            cv = (
                db.query(CV)
                .filter(CV.candidate_id == a.candidate_id)
                .order_by(CV.created_at.desc())
                .first()
            )
            cv_url = cv.file_url if cv else None
            m = scores.get(a.candidate_id)
            if m:
                match_score = m.score
                match_explanation = m.explanation
        out.append(
            {
                "application_id": a.id,
                "candidate_id": a.candidate_id,
                "full_name": full_name,
                "email": email,
                "headline": headline,
                "location": location,
                "avatar_url": avatar,
                "cv_url": cv_url,
                "status": a.status,
                "source": a.source,
                "applied_at": a.created_at,
                "match_score": match_score,
                "match_explanation": match_explanation,
            }
        )
    # Best match first; applicants without a score sort last but keep date order.
    out.sort(key=lambda x: (x["match_score"] is not None, x["match_score"] or 0), reverse=True)
    return out


def update_status(db: Session, app_id: uuid.UUID, recruiter_id: int, new_status: str) -> Application:
    app = db.query(Application).filter(Application.id == app_id).first()
    if app is None:
        raise HTTPException(status_code=404, detail="Application not found")
    job = db.query(JobOffer).filter(JobOffer.id == app.job_offer_id).first()
    if job is None or job.recruiter_id != recruiter_id:
        raise HTTPException(status_code=403, detail="Not your job's application")
    app.status = new_status
    db.commit()
    db.refresh(app)
    # Notify the candidate of the status change (Sprint 14). Public applicants
    # have no account (candidate_id is None) -> notify() is a no-op.
    from app.services import notification_service
    notification_service.notify(
        db, app.candidate_id, "Application update",
        f"Your application is now '{new_status}'.", "status",
    )
    return _attach_email(app)
