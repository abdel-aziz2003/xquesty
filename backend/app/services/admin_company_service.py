"""
app/services/admin_company_service.py
=====================================
MVC ROLE: **CONTROLLER** (backend). Admin full control over companies: list/
search, detail, update, delete, plus a company's jobs, applications, and matching.
"""

import uuid

from fastapi import HTTPException
from sqlalchemy import func, or_
from sqlalchemy.orm import Session, joinedload, selectinload

from app.models.application import Application
from app.models.company import CompanyProfile
from app.models.job import JobOffer
from app.models.matching import MatchingScore
from app.models.user import User
from app.services.admin_common import candidate_name, display_name

DEFAULT_LIMIT = 50
MAX_LIMIT = 200


def _owner_map(db: Session, ids) -> dict:
    if not ids:
        return {}
    # Eager-load the owner's profiles so display_name() doesn't lazy-load per row.
    owners = (
        db.query(User)
        .filter(User.id.in_(ids))
        .options(
            selectinload(User.candidate_profile),
            selectinload(User.recruiter_profile),
            selectinload(User.admin_profile),
        )
        .all()
    )
    return {u.id: u for u in owners}


def _job_ids_by_company(db: Session, company_ids) -> dict:
    out: dict = {}
    if not company_ids:
        return out
    for jid, cid in (
        db.query(JobOffer.id, JobOffer.company_id)
        .filter(JobOffer.company_id.in_(company_ids)).all()
    ):
        out.setdefault(cid, []).append(jid)
    return out


def list_companies(db: Session, q=None, limit: int = DEFAULT_LIMIT, offset: int = 0) -> tuple[list[dict], int]:
    """Paginated companies list.

    Perf (Sprint 18): eager-loads owner profiles, pushes search to SQL, and
    scopes the job/applicant-count lookups to the current page's companies
    instead of scanning the jobs and applications tables wholesale.
    """
    query = db.query(CompanyProfile)
    if q:
        needle = f"%{q.strip().lower()}%"
        query = query.filter(
            or_(
                func.lower(CompanyProfile.company_name).like(needle),
                func.lower(CompanyProfile.industry).like(needle),
                func.lower(CompanyProfile.location).like(needle),
            )
        )
    total = query.order_by(None).count()
    companies = (
        query.order_by(CompanyProfile.created_at.desc())
        .offset(offset).limit(limit).all()
    )

    owners = _owner_map(db, {c.recruiter_id for c in companies})
    jobs_by_company = _job_ids_by_company(db, [c.id for c in companies])
    all_jids = [jid for jids in jobs_by_company.values() for jid in jids]
    app_counts = dict(
        db.query(Application.job_offer_id, func.count(Application.id))
        .filter(Application.job_offer_id.in_(all_jids))
        .group_by(Application.job_offer_id).all()
    ) if all_jids else {}

    rows = []
    for c in companies:
        owner = owners.get(c.recruiter_id)
        jids = jobs_by_company.get(c.id, [])
        applicants = sum(int(app_counts.get(jid, 0)) for jid in jids)
        rows.append({
            "id": str(c.id), "company_name": c.company_name, "industry": c.industry,
            "website": c.website, "location": c.location, "logo_url": c.logo_url,
            "recruiter_id": c.recruiter_id,
            "owner_name": display_name(owner) if owner else None,
            "owner_email": owner.email if owner else None,
            "jobs_count": len(jids), "applicants_count": applicants,
            "created_at": c.created_at,
        })
    return rows, total


def _get_company(db: Session, company_id: uuid.UUID) -> CompanyProfile:
    c = db.query(CompanyProfile).filter(CompanyProfile.id == company_id).first()
    if c is None:
        raise HTTPException(status_code=404, detail="Company not found")
    return c


def get_company(db: Session, company_id: uuid.UUID) -> dict:
    c = _get_company(db, company_id)
    owner = db.query(User).filter(User.id == c.recruiter_id).first()
    jids = [j.id for j in db.query(JobOffer.id).filter(JobOffer.company_id == c.id).all()]
    applicants = (
        db.query(func.count(Application.id))
        .filter(Application.job_offer_id.in_(jids)).scalar() if jids else 0
    )
    return {
        "id": str(c.id), "company_name": c.company_name, "industry": c.industry,
        "website": c.website, "location": c.location, "logo_url": c.logo_url,
        "company_size": c.company_size, "description": c.description,
        "linkedin_url": c.linkedin_url, "recruiter_id": c.recruiter_id,
        "owner_name": display_name(owner) if owner else None,
        "owner_email": owner.email if owner else None,
        "jobs_count": len(jids), "applicants_count": int(applicants or 0),
        "created_at": c.created_at,
    }


def update_company(db: Session, company_id: uuid.UUID, data: dict) -> dict:
    c = _get_company(db, company_id)
    for field in ("company_name", "industry", "website", "location",
                  "company_size", "description", "linkedin_url"):
        if data.get(field) is not None:
            setattr(c, field, data[field])
    db.commit()
    return get_company(db, company_id)


def delete_company(db: Session, company_id: uuid.UUID) -> None:
    c = _get_company(db, company_id)
    db.delete(c)  # jobs cascade (delete-orphan + FK), then applications/matching via FK
    db.commit()


def company_jobs(db: Session, company_id: uuid.UUID) -> list[dict]:
    _get_company(db, company_id)
    jobs = db.query(JobOffer).filter(JobOffer.company_id == company_id).order_by(
        JobOffer.created_at.desc()).all()
    app_counts = dict(
        db.query(Application.job_offer_id, func.count(Application.id))
        .filter(Application.job_offer_id.in_([j.id for j in jobs]))
        .group_by(Application.job_offer_id).all()
    ) if jobs else {}
    return [{
        "id": str(j.id), "title": j.title, "status": j.status, "is_active": j.is_active,
        "applicants_count": int(app_counts.get(j.id, 0)), "created_at": j.created_at,
    } for j in jobs]


def company_applications(db: Session, company_id: uuid.UUID) -> list[dict]:
    _get_company(db, company_id)
    jobs = {j.id: j.title for j in db.query(JobOffer).filter(JobOffer.company_id == company_id).all()}
    if not jobs:
        return []
    apps = (
        db.query(Application).filter(Application.job_offer_id.in_(jobs.keys()))
        .options(joinedload(Application.candidate).joinedload(User.candidate_profile))
        .order_by(Application.created_at.desc()).all()
    )
    out = []
    for a in apps:
        cand = a.candidate
        prof = cand.candidate_profile if cand else None
        name = (f"{prof.first_name} {prof.last_name}".strip() if prof else None) or a.applicant_name
        out.append({
            "application_id": str(a.id), "job_title": jobs.get(a.job_offer_id),
            "candidate_name": name, "status": a.status, "applied_at": a.created_at,
        })
    return out


def company_matching(db: Session, company_id: uuid.UUID) -> list[dict]:
    _get_company(db, company_id)
    jobs = {j.id: j.title for j in db.query(JobOffer).filter(JobOffer.company_id == company_id).all()}
    if not jobs:
        return []
    rows = (
        db.query(MatchingScore).filter(MatchingScore.job_offer_id.in_(jobs.keys()))
        .options(joinedload(MatchingScore.candidate).joinedload(User.candidate_profile))
        .order_by(MatchingScore.score.desc()).all()
    )
    return [{
        "candidate_id": m.candidate_id,
        "candidate_name": candidate_name(m.candidate) if m.candidate else None,
        "job_title": jobs.get(m.job_offer_id), "score": m.score,
        "skills_score": m.skills_score, "experience_score": m.experience_score,
        "education_score": m.education_score, "explanation": m.explanation,
    } for m in rows]
