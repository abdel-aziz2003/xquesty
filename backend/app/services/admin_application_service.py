"""
app/services/admin_application_service.py
=========================================
MVC ROLE: **CONTROLLER** (backend). Platform-wide applications listing for the
admin Applications page (search + status filter), joined to candidate/job/company.
"""

from sqlalchemy import func, or_
from sqlalchemy.orm import Session, joinedload

from app.models.application import Application
from app.models.candidate import CandidateProfile
from app.models.company import CompanyProfile
from app.models.job import JobOffer
from app.models.user import User
from app.services.admin_common import candidate_name

DEFAULT_LIMIT = 50
MAX_LIMIT = 200


def list_all(db: Session, q: str | None = None, status: str | None = None,
             limit: int = DEFAULT_LIMIT, offset: int = 0) -> tuple[list[dict], int]:
    """Paginated platform applications list.

    Perf (Sprint 18): replaces two full-table scans (every job + every company)
    and a per-row candidate-profile lazy load with (a) an eager-loaded candidate
    profile, (b) a company lookup restricted to the page's jobs, and (c) SQL
    search across applicant/candidate/job/company via IN-subqueries (joins +
    DISTINCT would fail on the JSON `required_skills` column). Returns (rows, total).
    """
    query = db.query(Application)
    if status:
        query = query.filter(Application.status == status)
    if q:
        needle = f"%{q.strip().lower()}%"
        job_ids = db.query(JobOffer.id).filter(func.lower(JobOffer.title).like(needle))
        company_job_ids = (
            db.query(JobOffer.id)
            .join(CompanyProfile, CompanyProfile.id == JobOffer.company_id)
            .filter(func.lower(CompanyProfile.company_name).like(needle))
        )
        cand_ids = (
            db.query(User.id)
            .outerjoin(CandidateProfile, CandidateProfile.user_id == User.id)
            .filter(
                or_(
                    func.lower(User.email).like(needle),
                    func.lower(CandidateProfile.first_name).like(needle),
                    func.lower(CandidateProfile.last_name).like(needle),
                )
            )
        )
        query = query.filter(
            or_(
                func.lower(Application.applicant_name).like(needle),
                func.lower(Application.applicant_email).like(needle),
                Application.job_offer_id.in_(job_ids),
                Application.job_offer_id.in_(company_job_ids),
                Application.candidate_id.in_(cand_ids),
            )
        )

    total = query.order_by(None).count()
    apps = (
        query.options(joinedload(Application.candidate).joinedload(User.candidate_profile))
        .order_by(Application.created_at.desc())
        .offset(offset)
        .limit(limit)
        .all()
    )

    # Only the companies referenced by THIS page (not the whole table).
    company_ids = {a.job.company_id for a in apps if a.job}
    companies = (
        {c.id: c for c in db.query(CompanyProfile).filter(CompanyProfile.id.in_(company_ids)).all()}
        if company_ids else {}
    )

    rows = []
    for a in apps:
        job = a.job
        company = companies.get(job.company_id) if job else None
        cand = a.candidate
        name = (candidate_name(cand) if cand else None) or a.applicant_name
        email = (cand.email if cand else None) or a.applicant_email
        rows.append({
            "id": str(a.id), "candidate_id": a.candidate_id, "name": name, "email": email,
            "job_id": str(a.job_offer_id), "job_title": job.title if job else None,
            "company_name": company.company_name if company else None,
            "status": a.status, "source": a.source, "applied_at": a.created_at,
        })
    return rows, total
