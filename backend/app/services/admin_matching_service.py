"""
app/services/admin_matching_service.py
======================================
MVC ROLE: **CONTROLLER** (backend). Admin inspection of matching records with
filters (score range, company, job, candidate, recruiter), joined to candidate /
job / company.
"""

import uuid

from sqlalchemy.orm import Session, joinedload

from app.models.company import CompanyProfile
from app.models.job import JobOffer
from app.models.matching import MatchingScore
from app.models.user import User
from app.services.admin_common import candidate_name

DEFAULT_LIMIT = 50
MAX_LIMIT = 200


def list_records(db: Session, *, min_score=None, max_score=None, company_id=None,
                 job_id=None, candidate_id=None, recruiter_id=None,
                 limit: int = DEFAULT_LIMIT, offset: int = 0) -> tuple[list[dict], int]:
    """Paginated matching records.

    Perf (Sprint 18): eager-loads the candidate's profile (killing the per-row
    ``display_name`` lazy load) and restricts the job/company lookups to the
    page's job ids instead of scanning both whole tables. Returns (rows, total).
    """
    query = db.query(MatchingScore)
    if min_score is not None:
        query = query.filter(MatchingScore.score >= min_score)
    if max_score is not None:
        query = query.filter(MatchingScore.score <= max_score)
    if job_id is not None:
        query = query.filter(MatchingScore.job_offer_id == job_id)
    if candidate_id is not None:
        query = query.filter(MatchingScore.candidate_id == candidate_id)

    # company / recruiter filters resolve through the job offer.
    if company_id is not None or recruiter_id is not None:
        jq = db.query(JobOffer.id)
        if company_id is not None:
            jq = jq.filter(JobOffer.company_id == company_id)
        if recruiter_id is not None:
            jq = jq.filter(JobOffer.recruiter_id == recruiter_id)
        allowed = {row[0] for row in jq.all()}
        query = query.filter(MatchingScore.job_offer_id.in_(allowed or [uuid.uuid4()]))

    total = query.order_by(None).count()
    rows = (
        query.options(joinedload(MatchingScore.candidate).joinedload(User.candidate_profile))
        .order_by(MatchingScore.score.desc())
        .offset(offset)
        .limit(limit)
        .all()
    )

    # Only the jobs/companies referenced by THIS page.
    job_ids = {m.job_offer_id for m in rows}
    jobs = (
        {j.id: j for j in db.query(JobOffer).filter(JobOffer.id.in_(job_ids)).all()}
        if job_ids else {}
    )
    company_ids = {j.company_id for j in jobs.values()}
    companies = (
        {c.id: c for c in db.query(CompanyProfile).filter(CompanyProfile.id.in_(company_ids)).all()}
        if company_ids else {}
    )

    out = []
    for m in rows:
        job = jobs.get(m.job_offer_id)
        company = companies.get(job.company_id) if job else None
        out.append({
            "id": m.id, "candidate_id": m.candidate_id,
            "candidate_name": candidate_name(m.candidate) if m.candidate else None,
            "job_id": m.job_offer_id, "job_title": job.title if job else None,
            "company_id": str(company.id) if company else None,
            "company_name": company.company_name if company else None,
            "recruiter_id": job.recruiter_id if job else None,
            "score": m.score, "skills_score": m.skills_score,
            "experience_score": m.experience_score, "education_score": m.education_score,
            "explanation": m.explanation, "created_at": m.created_at,
        })
    return out, total
