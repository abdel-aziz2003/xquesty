"""
app/services/job_service.py
===========================
MVC ROLE: **CONTROLLER** (backend, business-logic layer). Job-offer logic the
router delegates to: listing a recruiter's jobs, fetching by id, and create/
update/delete with ownership + "company must exist" rules. Keeps the router thin.
"""

import uuid
from datetime import datetime, timezone

from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.models.application import Application
from app.models.company import CompanyProfile
from app.models.job import JobOffer
from app.models.job_link import JobOfferLink
from app.schemas.job import JobOfferCreate, JobOfferUpdate


def _attach_meta(db: Session, job: JobOffer) -> JobOffer:
    """Attach the public share slug + applicant count for the API response.

    These are not columns on job_offers: the slug lives in job_offer_links and
    the count is derived, so we hang them on the ORM instance (JobOfferOut reads
    them via from_attributes), mirroring the _attach_email pattern elsewhere."""
    link = (
        db.query(JobOfferLink)
        .filter(JobOfferLink.job_offer_id == job.id)
        .first()
    )
    job.public_slug = link.slug if link else None
    job.applicants_count = (
        db.query(Application).filter(Application.job_offer_id == job.id).count()
    )
    return job


def list_jobs_for_recruiter(db: Session, recruiter_id: int) -> list[JobOffer]:
    jobs = (
        db.query(JobOffer)
        .filter(JobOffer.recruiter_id == recruiter_id)
        .order_by(JobOffer.created_at.desc())
        .all()
    )
    return [_attach_meta(db, j) for j in jobs]


def get_job_by_id(db: Session, job_id: uuid.UUID) -> JobOffer | None:
    job = db.query(JobOffer).filter(JobOffer.id == job_id).first()
    return _attach_meta(db, job) if job else None


def _owned_job_or_error(db: Session, job_id: uuid.UUID, recruiter_id: int) -> JobOffer:
    job = get_job_by_id(db, job_id)
    if job is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Job not found")
    if job.recruiter_id != recruiter_id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Not your job")
    return job


def create_job(db: Session, recruiter_id: int, data: JobOfferCreate) -> JobOffer:
    """Create a job under the recruiter's company. 400 if no company yet."""
    company = (
        db.query(CompanyProfile)
        .filter(CompanyProfile.recruiter_id == recruiter_id)
        .first()
    )
    if company is None:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Create a company profile before posting a job.",
        )
    job = JobOffer(
        company_id=company.id,
        recruiter_id=recruiter_id,
        **data.model_dump(exclude_unset=True),
    )
    db.add(job)
    db.commit()
    db.refresh(job)
    # Every job gets a shareable public link automatically (Sprint 10 upgrade).
    from app.services import public_service
    public_service.create_or_get_link(db, job.id, recruiter_id)
    return _attach_meta(db, job)


def update_job(
    db: Session, job_id: uuid.UUID, recruiter_id: int, data: JobOfferUpdate
) -> JobOffer:
    job = _owned_job_or_error(db, job_id, recruiter_id)
    for field, value in data.model_dump(exclude_unset=True).items():
        setattr(job, field, value)
    db.commit()
    db.refresh(job)
    return _attach_meta(db, job)


def disable_job(db: Session, job_id: uuid.UUID, recruiter_id: int) -> JobOffer:
    """Soft-disable: hide from public/candidate views, keep in recruiter list."""
    job = _owned_job_or_error(db, job_id, recruiter_id)
    job.is_active = False
    db.commit()
    db.refresh(job)
    return _attach_meta(db, job)


def enable_job(db: Session, job_id: uuid.UUID, recruiter_id: int) -> JobOffer:
    """Re-enable a previously disabled job."""
    job = _owned_job_or_error(db, job_id, recruiter_id)
    job.is_active = True
    db.commit()
    db.refresh(job)
    return _attach_meta(db, job)


def archive_job(db: Session, job_id: uuid.UUID, recruiter_id: int) -> JobOffer:
    """Archive/remove: status -> archived + archived_at timestamp, also disabled."""
    job = _owned_job_or_error(db, job_id, recruiter_id)
    job.status = "archived"
    job.is_active = False
    job.archived_at = datetime.now(timezone.utc)
    db.commit()
    db.refresh(job)
    return _attach_meta(db, job)


def delete_job(db: Session, job_id: uuid.UUID, recruiter_id: int) -> None:
    job = _owned_job_or_error(db, job_id, recruiter_id)
    db.delete(job)
    db.commit()
