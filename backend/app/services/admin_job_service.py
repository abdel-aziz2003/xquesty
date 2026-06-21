"""
app/services/admin_job_service.py
=================================
MVC ROLE: **CONTROLLER** (backend). Admin full control over jobs: list/search/
filter, detail, update, delete, plus a job's applicants and matching scores.
"""

import uuid

from fastapi import HTTPException
from sqlalchemy import func, or_
from sqlalchemy.orm import Session, joinedload, selectinload

from app.models.application import Application
from app.models.company import CompanyProfile
from app.models.job import JobOffer
from app.models.matching import MatchingScore
from app.models.recruiter import RecruiterProfile
from app.models.user import User
from app.services.admin_common import candidate_name, display_name

DEFAULT_LIMIT = 50
MAX_LIMIT = 200


def _company_map(db: Session, ids) -> dict:
    if not ids:
        return {}
    return {c.id: c for c in db.query(CompanyProfile).filter(CompanyProfile.id.in_(ids)).all()}


def _recruiter_map(db: Session, ids) -> dict:
    if not ids:
        return {}
    recruiters = (
        db.query(User).filter(User.id.in_(ids))
        .options(
            selectinload(User.candidate_profile),
            selectinload(User.recruiter_profile),
            selectinload(User.admin_profile),
        )
        .all()
    )
    return {u.id: u for u in recruiters}


def _counts(db: Session, job_ids):
    """Applicant counts + average match score, scoped to the given job ids."""
    if not job_ids:
        return {}, {}
    app_counts = dict(
        db.query(Application.job_offer_id, func.count(Application.id))
        .filter(Application.job_offer_id.in_(job_ids))
        .group_by(Application.job_offer_id).all()
    )
    avg_scores = dict(
        db.query(MatchingScore.job_offer_id, func.avg(MatchingScore.score))
        .filter(MatchingScore.job_offer_id.in_(job_ids))
        .group_by(MatchingScore.job_offer_id).all()
    )
    return app_counts, avg_scores


def list_jobs(db: Session, q=None, status=None, company_id=None, recruiter_id=None,
              limit: int = DEFAULT_LIMIT, offset: int = 0) -> tuple[list[dict], int]:
    """Paginated jobs list.

    Perf (Sprint 18): the old version loaded the entire companies table and ran
    aggregate counts across every application/matching row, then resolved
    recruiter names via per-row lazy loads. We now paginate first and resolve
    companies/recruiters/counts only for the current page, with search pushed
    to SQL (title + company name + recruiter name/email).
    """
    query = db.query(JobOffer)
    if status:
        query = query.filter(JobOffer.status == status)
    if company_id:
        query = query.filter(JobOffer.company_id == company_id)
    if recruiter_id:
        query = query.filter(JobOffer.recruiter_id == recruiter_id)
    if q:
        needle = f"%{q.strip().lower()}%"
        # IN-subqueries (not joins) so we avoid row duplication — important because
        # DISTINCT over JobOffer would fail on the JSON `required_skills` column.
        company_ids = db.query(CompanyProfile.id).filter(
            func.lower(CompanyProfile.company_name).like(needle)
        )
        recruiter_ids = (
            db.query(User.id)
            .outerjoin(RecruiterProfile, RecruiterProfile.user_id == User.id)
            .filter(
                or_(
                    func.lower(User.email).like(needle),
                    func.lower(RecruiterProfile.first_name).like(needle),
                    func.lower(RecruiterProfile.last_name).like(needle),
                )
            )
        )
        query = query.filter(
            or_(
                func.lower(JobOffer.title).like(needle),
                JobOffer.company_id.in_(company_ids),
                JobOffer.recruiter_id.in_(recruiter_ids),
            )
        )

    total = query.order_by(None).count()
    jobs = (
        query.order_by(JobOffer.created_at.desc())
        .offset(offset).limit(limit).all()
    )

    companies = _company_map(db, {j.company_id for j in jobs})
    recruiters = _recruiter_map(db, {j.recruiter_id for j in jobs})
    app_counts, avg_scores = _counts(db, [j.id for j in jobs])

    rows = []
    for j in jobs:
        c = companies.get(j.company_id)
        r = recruiters.get(j.recruiter_id)
        rows.append({
            "id": j.id, "title": j.title, "status": j.status, "is_active": j.is_active,
            "location": j.location, "employment_type": j.employment_type,
            "company_id": j.company_id, "company_name": c.company_name if c else None,
            "recruiter_id": j.recruiter_id, "recruiter_name": display_name(r) if r else None,
            "applicants_count": int(app_counts.get(j.id, 0)),
            "avg_match": round(float(avg_scores[j.id]), 1) if avg_scores.get(j.id) is not None else None,
            "created_at": j.created_at,
        })
    return rows, total


def _get_job(db: Session, job_id: uuid.UUID) -> JobOffer:
    job = db.query(JobOffer).filter(JobOffer.id == job_id).first()
    if job is None:
        raise HTTPException(status_code=404, detail="Job not found")
    return job


def get_job(db: Session, job_id: uuid.UUID) -> dict:
    job = _get_job(db, job_id)
    c = db.query(CompanyProfile).filter(CompanyProfile.id == job.company_id).first()
    r = db.query(User).filter(User.id == job.recruiter_id).first()
    app_count = db.query(Application).filter(Application.job_offer_id == job.id).count()
    avg = db.query(func.avg(MatchingScore.score)).filter(MatchingScore.job_offer_id == job.id).scalar()
    return {
        "id": job.id, "title": job.title, "status": job.status, "is_active": job.is_active,
        "location": job.location, "employment_type": job.employment_type,
        "experience_level": job.experience_level, "salary_min": job.salary_min,
        "salary_max": job.salary_max, "required_skills": job.required_skills,
        "description": job.description, "company_id": job.company_id,
        "company_name": c.company_name if c else None,
        "recruiter_id": job.recruiter_id, "recruiter_name": display_name(r) if r else None,
        "applicants_count": app_count,
        "avg_match": round(float(avg), 1) if avg is not None else None,
        "created_at": job.created_at,
        "company": {"id": str(c.id), "name": c.company_name, "industry": c.industry,
                    "location": c.location} if c else None,
        "recruiter": {"id": r.id, "email": r.email, "full_name": display_name(r)} if r else None,
    }


def update_job(db: Session, job_id: uuid.UUID, data: dict) -> dict:
    job = _get_job(db, job_id)
    for field in ("title", "description", "status", "is_active", "location",
                  "employment_type", "experience_level", "salary_min", "salary_max"):
        if data.get(field) is not None:
            setattr(job, field, data[field])
    db.commit()
    return get_job(db, job_id)


def delete_job(db: Session, job_id: uuid.UUID) -> None:
    job = _get_job(db, job_id)
    db.delete(job)  # applications + matching cascade via FK ondelete CASCADE
    db.commit()


def job_applications(db: Session, job_id: uuid.UUID) -> list[dict]:
    _get_job(db, job_id)
    apps = (
        db.query(Application).filter(Application.job_offer_id == job_id)
        .options(joinedload(Application.candidate).joinedload(User.candidate_profile))
        .order_by(Application.created_at.desc()).all()
    )
    scores = dict(
        db.query(MatchingScore.candidate_id, MatchingScore.score)
        .filter(MatchingScore.job_offer_id == job_id).all()
    )
    out = []
    for a in apps:
        cand = a.candidate
        prof = cand.candidate_profile if cand else None
        name = (f"{prof.first_name} {prof.last_name}".strip() if prof else None) or a.applicant_name
        email = (cand.email if cand else None) or a.applicant_email
        out.append({
            "application_id": a.id, "candidate_id": a.candidate_id,
            "candidate_profile_id": prof.id if prof else None,
            "name": name, "email": email, "status": a.status, "source": a.source,
            "applied_at": a.created_at,
            "match_score": float(scores[a.candidate_id]) if a.candidate_id in scores else None,
        })
    return out


def job_matching(db: Session, job_id: uuid.UUID) -> list[dict]:
    _get_job(db, job_id)
    rows = (
        db.query(MatchingScore).filter(MatchingScore.job_offer_id == job_id)
        .options(joinedload(MatchingScore.candidate).joinedload(User.candidate_profile))
        .order_by(MatchingScore.score.desc()).all()
    )
    out = []
    for m in rows:
        out.append({
            "candidate_id": m.candidate_id,
            "candidate_name": candidate_name(m.candidate) if m.candidate else None,
            "score": m.score, "skills_score": m.skills_score,
            "experience_score": m.experience_score, "education_score": m.education_score,
            "explanation": m.explanation,
        })
    return out
