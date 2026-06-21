"""
app/services/dashboard_service.py
=================================
MVC ROLE: **CONTROLLER** (backend, business logic). Aggregates live stats for the
role dashboards from existing tables (jobs, applications, company, cvs, matching).
No new storage — pure read/aggregate.
"""

from sqlalchemy.orm import Session

from app.models.application import Application
from app.models.candidate import CandidateProfile
from app.models.company import CompanyProfile
from app.models.cv import CV
from app.models.job import JobOffer
from app.models.matching import MatchingScore


def _applicant_label(app: Application) -> str | None:
    try:
        return (app.candidate.email if app.candidate else None) or app.applicant_email
    except Exception:
        return app.applicant_email


def recruiter_stats(db: Session, recruiter_id: int) -> dict:
    jobs = db.query(JobOffer).filter(JobOffer.recruiter_id == recruiter_id).all()
    job_ids = [j.id for j in jobs]
    job_title = {j.id: j.title for j in jobs}

    apps = (
        db.query(Application).filter(Application.job_offer_id.in_(job_ids)).all()
        if job_ids
        else []
    )

    def by(status):
        return sum(1 for a in apps if a.status == status)

    recent = sorted(apps, key=lambda a: a.created_at or 0, reverse=True)[:8]
    company = (
        db.query(CompanyProfile)
        .filter(CompanyProfile.recruiter_id == recruiter_id)
        .first()
    )

    return {
        "active_jobs": sum(1 for j in jobs if j.status == "open"),
        "total_jobs": len(jobs),
        "total_applicants": len(apps),
        "new_applications": by("applied"),
        "shortlisted": by("shortlisted"),
        "positions_filled": by("accepted"),
        "has_company": company is not None,
        "pipeline": [
            {"stage": "Applied", "count": by("applied")},
            {"stage": "Reviewing", "count": by("reviewing")},
            {"stage": "Shortlisted", "count": by("shortlisted")},
            {"stage": "Accepted", "count": by("accepted")},
        ],
        "recent_applications": [
            {
                "id": str(a.id),
                "applicant": _applicant_label(a),
                "role": job_title.get(a.job_offer_id),
                "status": a.status,
                "created_at": a.created_at,
            }
            for a in recent
        ],
    }


def candidate_stats(db: Session, candidate_id: int) -> dict:
    apps = (
        db.query(Application).filter(Application.candidate_id == candidate_id).all()
    )

    def by(status):
        return sum(1 for a in apps if a.status == status)

    recent = sorted(apps, key=lambda a: a.created_at or 0, reverse=True)[:8]
    cv_count = db.query(CV).filter(CV.candidate_id == candidate_id).count()
    profile = (
        db.query(CandidateProfile)
        .filter(CandidateProfile.user_id == candidate_id)
        .first()
    )
    matches = (
        db.query(MatchingScore).filter(MatchingScore.candidate_id == candidate_id).all()
    )
    top = max((m.score for m in matches), default=None)

    # Scheduled interviews on this candidate's applications (Sprint 13).
    from app.models.interview import Interview
    interviews = (
        db.query(Interview)
        .join(Application, Interview.application_id == Application.id)
        .filter(Application.candidate_id == candidate_id, Interview.status == "scheduled")
        .count()
    )

    return {
        "total_applications": len(apps),
        "in_review": by("reviewing"),
        "interviews": interviews,
        "offers": by("accepted"),
        "cv_count": cv_count,
        "profile_complete": profile is not None and bool(profile.first_name and profile.last_name),
        "recommendation_count": len(matches),
        "top_match_score": top,
        "recent_applications": [
            {
                "id": str(a.id),
                "applicant": None,
                "role": (a.job.title if a.job else None),
                "status": a.status,
                "created_at": a.created_at,
            }
            for a in recent
        ],
    }
