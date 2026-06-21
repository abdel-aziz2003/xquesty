"""
app/services/public_service.py
==============================
MVC ROLE: **CONTROLLER** (backend, business logic) for public job links:
create/get a recruiter's job link, resolve a slug to a public job view, and
record an anonymous (public) application.
"""

import secrets
import uuid
from datetime import datetime, timezone

from fastapi import HTTPException, status
from sqlalchemy import func
from sqlalchemy.orm import Session

from app.models.application import Application
from app.models.company import CompanyProfile
from app.models.job import JobOffer
from app.models.job_link import JobOfferLink

# A job is unavailable to the public when it is disabled or in a terminal status.
_UNAVAILABLE_STATUSES = {"closed", "archived"}


def _new_slug() -> str:
    return secrets.token_urlsafe(8)[:16]


def create_or_get_link(db: Session, job_id: uuid.UUID, recruiter_id: int) -> JobOfferLink:
    """Create (or return the existing) public link for a job the recruiter owns."""
    job = db.query(JobOffer).filter(JobOffer.id == job_id).first()
    if job is None:
        raise HTTPException(status_code=404, detail="Job not found")
    if job.recruiter_id != recruiter_id:
        raise HTTPException(status_code=403, detail="Not your job")
    link = db.query(JobOfferLink).filter(JobOfferLink.job_offer_id == job_id).first()
    if link:
        return link
    link = JobOfferLink(job_offer_id=job_id, slug=_new_slug(), is_active=True)
    db.add(link)
    db.commit()
    db.refresh(link)
    return link


def regenerate_link(db: Session, job_id: uuid.UUID, recruiter_id: int) -> JobOfferLink:
    """Issue a fresh slug for an owned job's link (the old slug stops resolving)."""
    job = db.query(JobOffer).filter(JobOffer.id == job_id).first()
    if job is None:
        raise HTTPException(status_code=404, detail="Job not found")
    if job.recruiter_id != recruiter_id:
        raise HTTPException(status_code=403, detail="Not your job")
    link = db.query(JobOfferLink).filter(JobOfferLink.job_offer_id == job_id).first()
    if link is None:
        link = JobOfferLink(job_offer_id=job_id, slug=_new_slug(), is_active=True)
        db.add(link)
    else:
        link.slug = _new_slug()
        link.is_active = True
        link.regenerated_at = datetime.now(timezone.utc)
    db.commit()
    db.refresh(link)
    return link


def _public_job_payload(db: Session, job: JobOffer) -> dict:
    company = db.query(CompanyProfile).filter(CompanyProfile.id == job.company_id).first()
    return {
        "id": job.id,
        "title": job.title,
        "description": job.description,
        "location": job.location,
        "employment_type": job.employment_type,
        "experience_level": job.experience_level,
        "salary_min": job.salary_min,
        "salary_max": job.salary_max,
        "required_skills": job.required_skills,
        "status": job.status,
        "is_active": job.is_active,
        "company_name": company.company_name if company else None,
        "posted_at": job.created_at,
    }


def _unavailable(job: JobOffer | None) -> bool:
    """True when a job cannot be viewed/applied to via its public link."""
    return (
        job is None
        or not job.is_active
        or job.status in _UNAVAILABLE_STATUSES
    )


def get_public_job(db: Session, slug: str) -> dict:
    """Resolve an active slug to a sanitized public job view (404 otherwise)."""
    link = db.query(JobOfferLink).filter(JobOfferLink.slug == slug).first()
    if link is None or not link.is_active:
        raise HTTPException(status_code=404, detail="Job link not found")
    job = db.query(JobOffer).filter(JobOffer.id == link.job_offer_id).first()
    if _unavailable(job):
        raise HTTPException(status_code=404, detail="This job is no longer available")
    return _public_job_payload(db, job)


def public_apply(db: Session, slug: str, name: str, email: str, cover_letter: str | None) -> Application:
    """Record an anonymous application against the slug's job."""
    link = db.query(JobOfferLink).filter(JobOfferLink.slug == slug).first()
    if link is None or not link.is_active:
        raise HTTPException(status_code=404, detail="Job link not found")
    job = db.query(JobOffer).filter(JobOffer.id == link.job_offer_id).first()
    if _unavailable(job):
        raise HTTPException(status_code=404, detail="This job is no longer available")
    # Prevent the same email from applying twice to the same job via the public link.
    norm_email = (email or "").strip().lower()
    dup = (
        db.query(Application)
        .filter(
            Application.job_offer_id == job.id,
            func.lower(Application.applicant_email) == norm_email,
        )
        .first()
    )
    if dup is not None:
        raise HTTPException(status_code=409, detail="You have already applied to this job.")
    app = Application(
        candidate_id=None,
        job_offer_id=job.id,
        status="applied",
        cover_letter=cover_letter,
        applicant_name=name,
        applicant_email=email,
        source="public",
    )
    db.add(app)
    db.commit()
    db.refresh(app)
    # Notify the recruiter who owns the job about the public application (Sprint 14).
    from app.services import notification_service
    notification_service.notify(
        db, job.recruiter_id, "New application",
        f"{name} applied to {job.title} via your public link.", "application",
    )
    return app
