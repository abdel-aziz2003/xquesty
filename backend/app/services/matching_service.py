"""
app/services/matching_service.py
================================
MVC ROLE: **CONTROLLER** (backend, business logic). The **rule-based** matching
engine (Sprint 9 — deliberately simple, not ML):

  score = 0.60*skills + 0.25*experience + 0.15*education

  * skills_score     = matched required-skills / total required-skills * 100
                       (candidate skills come from their latest CV, Sprint 8)
  * experience_score = min(#parsed-experience-entries * 25, 100)
  * education_score  = 60 (neutral placeholder — no education data yet)

Recalculation scores every **applicant** of a job; results are upserted into
`matching_scores` (one row per candidate+job) and read back by recruiters and
candidates.
"""

import uuid

from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.models.application import Application
from app.models.cv import CV
from app.models.job import JobOffer
from app.models.matching import MatchingScore

SKILLS_WEIGHT = 0.60
EXPERIENCE_WEIGHT = 0.25
EDUCATION_WEIGHT = 0.15
EDUCATION_PLACEHOLDER = 60.0


def _latest_cv(db: Session, candidate_id: int) -> CV | None:
    return (
        db.query(CV)
        .filter(CV.candidate_id == candidate_id)
        .order_by(CV.created_at.desc())
        .first()
    )


def compute_scores(required_skills, cand_skills, exp_count):
    """Pure scoring function — returns the four scores + an explanation string."""
    required = [s for s in (required_skills or []) if s]
    cand_lower = {s.lower() for s in (cand_skills or [])}
    matched = [s for s in required if s.lower() in cand_lower]

    skills_score = round(len(matched) / len(required) * 100, 1) if required else 0.0
    experience_score = float(min(exp_count * 25, 100))
    education_score = EDUCATION_PLACEHOLDER
    score = round(
        SKILLS_WEIGHT * skills_score
        + EXPERIENCE_WEIGHT * experience_score
        + EDUCATION_WEIGHT * education_score,
        1,
    )

    if required:
        explanation = (
            f"Matched {len(matched)}/{len(required)} required skills"
            + (f": {', '.join(matched)}." if matched else " — no overlapping skills yet.")
        )
    else:
        explanation = "This job lists no required skills; score is based on experience."
    return {
        "score": score,
        "skills_score": skills_score,
        "experience_score": experience_score,
        "education_score": education_score,
        "explanation": explanation,
    }


def _attach_email(m: MatchingScore) -> MatchingScore:
    try:
        m.candidate_email = m.candidate.email if m.candidate else None
    except Exception:
        m.candidate_email = None
    return m


def _upsert(db: Session, candidate_id: int, job: JobOffer) -> MatchingScore:
    cv = _latest_cv(db, candidate_id)
    cand_skills = (cv.parsed_skills if cv else None) or []
    exp_count = len(cv.parsed_experience) if (cv and cv.parsed_experience) else 0
    parts = compute_scores(job.required_skills, cand_skills, exp_count)

    row = (
        db.query(MatchingScore)
        .filter(
            MatchingScore.candidate_id == candidate_id,
            MatchingScore.job_offer_id == job.id,
        )
        .first()
    )
    if row is None:
        row = MatchingScore(candidate_id=candidate_id, job_offer_id=job.id)
        db.add(row)
    for k, v in parts.items():
        setattr(row, k, v)
    return row


def recalc_for_job(db: Session, job_id: uuid.UUID, recruiter_id: int) -> list[MatchingScore]:
    job = db.query(JobOffer).filter(JobOffer.id == job_id).first()
    if job is None:
        raise HTTPException(status_code=404, detail="Job not found")
    if job.recruiter_id != recruiter_id:
        raise HTTPException(status_code=403, detail="Not your job")

    candidate_ids = [
        a.candidate_id
        for a in db.query(Application).filter(Application.job_offer_id == job_id).all()
    ]
    for cid in set(candidate_ids):
        _upsert(db, cid, job)
    db.commit()
    return list_for_job(db, job_id, recruiter_id)


def list_for_job(db: Session, job_id: uuid.UUID, recruiter_id: int) -> list[MatchingScore]:
    job = db.query(JobOffer).filter(JobOffer.id == job_id).first()
    if job is None:
        raise HTTPException(status_code=404, detail="Job not found")
    if job.recruiter_id != recruiter_id:
        raise HTTPException(status_code=403, detail="Not your job")
    rows = (
        db.query(MatchingScore)
        .filter(MatchingScore.job_offer_id == job_id)
        .order_by(MatchingScore.score.desc())
        .all()
    )
    return [_attach_email(r) for r in rows]


def list_for_candidate(db: Session, candidate_id: int) -> list[MatchingScore]:
    return (
        db.query(MatchingScore)
        .filter(MatchingScore.candidate_id == candidate_id)
        .order_by(MatchingScore.score.desc())
        .all()
    )
