"""
app/services/candidate_service.py
=================================
MVC ROLE: **CONTROLLER** (backend, business-logic layer). The candidate-profile
logic the router delegates to: lookups, the "one profile per user" rule (409),
the "no profile yet" rule (404), and persistence. It sits between the router's
HTTP layer and the Model (ORM), keeping the router thin.

  * get_profile_by_user — find the current user's profile (or None)
  * get_profile_by_id   — find a profile by its UUID (or None)
  * create_profile      — 409 if one already exists, else INSERT
  * update_profile      — 404 if none, else apply provided fields + save
"""

import uuid
from pathlib import Path

from fastapi import HTTPException, status
from sqlalchemy import Text, or_
from sqlalchemy.orm import Session

from app.core.security import hash_password, verify_password
from app.models.application import Application
from app.models.candidate import CandidateProfile
from app.models.company import CompanyProfile
from app.models.cv import CV
from app.models.job import JobOffer
from app.models.user import User
from app.schemas.candidate import (
    CandidateMeUpdate,
    CandidateProfileCreate,
    CandidateProfileUpdate,
)
from app.services import matching_service


def get_profile_by_user(db: Session, user_id: int) -> CandidateProfile | None:
    return (
        db.query(CandidateProfile)
        .filter(CandidateProfile.user_id == user_id)
        .first()
    )


def get_profile_by_id(db: Session, profile_id: uuid.UUID) -> CandidateProfile | None:
    return (
        db.query(CandidateProfile)
        .filter(CandidateProfile.id == profile_id)
        .first()
    )


def create_profile(
    db: Session, user_id: int, data: CandidateProfileCreate
) -> CandidateProfile:
    """Create the current user's profile. 409 if they already have one."""
    if get_profile_by_user(db, user_id):
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Profile already exists. Use PUT to update it.",
        )
    profile = CandidateProfile(user_id=user_id, **data.model_dump(exclude_unset=True))
    db.add(profile)
    db.commit()
    db.refresh(profile)  # reload DB-generated id/timestamps
    return profile


def update_profile(
    db: Session, user_id: int, data: CandidateProfileUpdate
) -> CandidateProfile:
    """Update the current user's profile (partial). 404 if there is none yet."""
    profile = get_profile_by_user(db, user_id)
    if profile is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Profile not found. Use POST to create it first.",
        )
    # Apply only the fields the client actually sent (partial update).
    for field, value in data.model_dump(exclude_unset=True).items():
        setattr(profile, field, value)
    db.commit()
    db.refresh(profile)
    return profile


# ===========================================================================
# Sprint 12 — Candidate Dashboard & Settings upgrade
# ===========================================================================

# Avatars are stored alongside CVs under backend/uploads, served read-only at
# /files by main.py (so an uploaded avatar URL is "/files/avatars/<id>.<ext>").
UPLOAD_ROOT = Path(__file__).resolve().parents[2] / "uploads"
AVATAR_DIR = UPLOAD_ROOT / "avatars"
# Accepted image formats for the profile picture (Sprint 12 spec).
AVATAR_EXT = {".png", ".jpg", ".jpeg", ".webp"}
AVATAR_MAX_BYTES = 2 * 1024 * 1024  # 2 MB
# Magic-byte signatures so we reject files that merely have an image extension.
_PNG_SIG = b"\x89PNG\r\n\x1a\n"
_JPG_SIG = b"\xff\xd8\xff"


def _looks_like_image(content: bytes, ext: str) -> bool:
    if ext == ".png":
        return content.startswith(_PNG_SIG)
    if ext in (".jpg", ".jpeg"):
        return content.startswith(_JPG_SIG)
    if ext == ".webp":
        # RIFF....WEBP container.
        return content[:4] == b"RIFF" and content[8:12] == b"WEBP"
    return False


def fallback_avatar(gender: str | None) -> str:
    """Static fallback avatar path used when no picture has been uploaded.

    Served from the frontend's /public/avatars folder; the frontend resolves the
    same mapping, so this stays a single source of truth for the API response.
    """
    g = (gender or "").strip().lower()
    if g == "male":
        return "/avatars/candidate-male.svg"
    if g == "female":
        return "/avatars/candidate-female.svg"
    return "/avatars/candidate-generic.svg"


def me_payload(db: Session, user: User) -> dict:
    """Build the combined account + profile dict for GET /candidate/me."""
    profile = get_profile_by_user(db, user.id)
    full_name = None
    if profile and (profile.first_name or profile.last_name):
        full_name = " ".join(
            p for p in (profile.first_name, profile.last_name) if p
        ).strip()
    avatar = (profile.profile_picture_url if profile else None) or fallback_avatar(
        profile.gender if profile else None
    )
    return {
        "user_id": user.id,
        "email": user.email,
        "role": user.role,
        "profile_id": profile.id if profile else None,
        "first_name": profile.first_name if profile else None,
        "last_name": profile.last_name if profile else None,
        "full_name": full_name,
        "phone": profile.phone if profile else None,
        "country": profile.country if profile else None,
        "city": profile.city if profile else None,
        "headline": profile.headline if profile else None,
        "bio": profile.bio if profile else None,
        "gender": profile.gender if profile else None,
        "profile_picture_url": profile.profile_picture_url if profile else None,
        "avatar_url": avatar,
    }


def upsert_me(db: Session, user_id: int, data: CandidateMeUpdate) -> CandidateProfile:
    """Create-or-update the candidate's profile from the settings form.

    Creating requires first_name + last_name (a profile needs a name); updating
    is fully partial. 422-style guard raised as 400 with a clear message.
    """
    profile = get_profile_by_user(db, user_id)
    fields = data.model_dump(exclude_unset=True)
    if profile is None:
        if not fields.get("first_name") or not fields.get("last_name"):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="first_name and last_name are required to create your profile.",
            )
        profile = CandidateProfile(user_id=user_id, **fields)
        db.add(profile)
    else:
        for field, value in fields.items():
            setattr(profile, field, value)
    db.commit()
    db.refresh(profile)
    return profile


def save_avatar(db: Session, user_id: int, filename: str, content: bytes) -> CandidateProfile:
    """Validate + store an uploaded avatar, then point the profile at it."""
    profile = get_profile_by_user(db, user_id)
    if profile is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Create your profile before uploading a picture.",
        )
    ext = Path(filename or "").suffix.lower()
    if ext not in AVATAR_EXT:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Unsupported image type. Allowed: {sorted(AVATAR_EXT)}",
        )
    if len(content) == 0:
        raise HTTPException(status_code=400, detail="Empty file.")
    if len(content) > AVATAR_MAX_BYTES:
        raise HTTPException(status_code=400, detail="Image too large (max 2MB).")
    if not _looks_like_image(content, ext):
        raise HTTPException(status_code=400, detail="File content is not a valid image.")

    AVATAR_DIR.mkdir(parents=True, exist_ok=True)
    stored = f"{uuid.uuid4()}{ext}"
    (AVATAR_DIR / stored).write_bytes(content)

    # Best-effort cleanup of a previously uploaded avatar.
    old = profile.profile_picture_url
    if old and old.startswith("/files/avatars/"):
        try:
            prev = AVATAR_DIR / Path(old).name
            if prev.exists():
                prev.unlink()
        except Exception:
            pass

    profile.profile_picture_url = f"/files/avatars/{stored}"
    db.commit()
    db.refresh(profile)
    return profile


def change_email(db: Session, user: User, new_email: str, current_password: str) -> User:
    """Change the login email after re-authenticating with the current password."""
    if not verify_password(current_password, user.password_hash):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Current password is incorrect.")
    new_email = new_email.strip().lower()
    if new_email == user.email.lower():
        raise HTTPException(status_code=400, detail="That is already your email.")
    existing = db.query(User).filter(User.email == new_email).first()
    if existing is not None:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Email already in use.")
    user.email = new_email
    db.commit()
    db.refresh(user)
    return user


def change_password(db: Session, user: User, current_password: str, new_password: str) -> None:
    """Change the password after verifying the current one. New hash via bcrypt."""
    if not verify_password(current_password, user.password_hash):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Current password is incorrect.")
    if verify_password(new_password, user.password_hash):
        raise HTTPException(status_code=400, detail="New password must differ from the current one.")
    user.password_hash = hash_password(new_password)
    db.commit()


# --- Recommended jobs + job details ----------------------------------------

def _latest_cv_skills(db: Session, candidate_id: int) -> tuple[list[str], int]:
    cv = (
        db.query(CV)
        .filter(CV.candidate_id == candidate_id)
        .order_by(CV.created_at.desc())
        .first()
    )
    skills = (cv.parsed_skills if cv else None) or []
    exp = len(cv.parsed_experience) if (cv and cv.parsed_experience) else 0
    return skills, exp


def _enrich_job(job: JobOffer, company: CompanyProfile | None, cand_skills, exp_count,
                applied_ids: set[uuid.UUID]) -> dict:
    """Shape one JobOffer into the candidate-facing dict (company + live match)."""
    parts = matching_service.compute_scores(job.required_skills, cand_skills, exp_count)
    required = [s for s in (job.required_skills or []) if s]
    cand_lower = {s.lower() for s in (cand_skills or [])}
    matched = [s for s in required if s.lower() in cand_lower]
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
        "created_at": job.created_at,
        "company_id": job.company_id,
        "company_name": company.company_name if company else None,
        "company_logo_url": company.logo_url if company else None,
        "company_website": company.website if company else None,
        "company_location": company.location if company else None,
        "company_description": company.description if company else None,
        "match_score": parts["score"],
        "skills_score": parts["skills_score"],
        "matched_skills": matched,
        "match_explanation": parts["explanation"],
        "already_applied": job.id in applied_ids,
    }


def list_recommended_jobs(
    db: Session,
    candidate_id: int,
    *,
    search: str | None = None,
    location: str | None = None,
    skills: str | None = None,
    page: int = 1,
    limit: int = 10,
) -> dict:
    """Search OPEN jobs and rank them by the candidate's live match score.

    Filters (all optional, AND-combined):
      * search   — matches job title, description, location, skills, or company name
      * location — substring match on the job location
      * skills   — comma-separated; a job matches if it requires ANY of them
    Pagination is applied after ranking so the best matches surface first.
    """
    page = max(1, page)
    limit = max(1, min(limit, 50))

    q = (
        db.query(JobOffer, CompanyProfile)
        .join(CompanyProfile, JobOffer.company_id == CompanyProfile.id)
        .filter(JobOffer.status == "open")
    )
    if location:
        q = q.filter(JobOffer.location.ilike(f"%{location.strip()}%"))
    if search:
        term = f"%{search.strip()}%"
        q = q.filter(
            or_(
                JobOffer.title.ilike(term),
                JobOffer.description.ilike(term),
                JobOffer.location.ilike(term),
                CompanyProfile.company_name.ilike(term),
                JobOffer.required_skills.cast(Text).ilike(term),
            )
        )

    rows = q.all()

    # Skills filter (any-match) is applied in Python because required_skills is a
    # portable JSON list, not a relational column we can index/search natively.
    wanted = [s.strip().lower() for s in (skills or "").split(",") if s.strip()]
    if wanted:
        rows = [
            (job, company)
            for job, company in rows
            if any(w in {x.lower() for x in (job.required_skills or [])} for w in wanted)
        ]

    cand_skills, exp_count = _latest_cv_skills(db, candidate_id)
    applied_ids = {
        a.job_offer_id
        for a in db.query(Application).filter(Application.candidate_id == candidate_id).all()
    }

    enriched = [
        _enrich_job(job, company, cand_skills, exp_count, applied_ids)
        for job, company in rows
    ]
    # Best match first, then newest.
    enriched.sort(key=lambda j: (j["match_score"] or 0, j["created_at"]), reverse=True)

    total = len(enriched)
    pages = (total + limit - 1) // limit if total else 0
    start = (page - 1) * limit
    items = enriched[start : start + limit]
    return {"items": items, "total": total, "page": page, "limit": limit, "pages": pages}


def get_job_for_candidate(db: Session, candidate_id: int, job_id: uuid.UUID) -> dict:
    """Full candidate-facing job details (company + live match + applied flag)."""
    job = db.query(JobOffer).filter(JobOffer.id == job_id).first()
    if job is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Job not found")
    company = (
        db.query(CompanyProfile).filter(CompanyProfile.id == job.company_id).first()
    )
    cand_skills, exp_count = _latest_cv_skills(db, candidate_id)
    applied = (
        db.query(Application)
        .filter(
            Application.candidate_id == candidate_id,
            Application.job_offer_id == job_id,
        )
        .first()
        is not None
    )
    return _enrich_job(job, company, cand_skills, exp_count, {job_id} if applied else set())
