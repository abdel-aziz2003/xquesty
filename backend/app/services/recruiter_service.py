"""
app/services/recruiter_service.py
=================================
MVC ROLE: **CONTROLLER** (backend, business-logic layer). The recruiter-profile
logic the router delegates to: lookups, the "one profile per user" rule (409),
the "no profile yet" rule (404), and persistence. It sits between the router's
HTTP layer and the Model (ORM), keeping the router thin.

  * get_profile_by_user — find the current user's profile (or None)
  * create_profile      — 409 if one already exists, else INSERT
  * update_profile      — 404 if none, else apply provided fields + save
"""

import uuid
from pathlib import Path

from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.core.security import hash_password, verify_password
from app.models.application import Application
from app.models.candidate import CandidateProfile
from app.models.cv import CV
from app.models.job import JobOffer
from app.models.matching import MatchingScore
from app.models.recruiter import RecruiterProfile
from app.models.user import User
from app.schemas.recruiter import (
    RecruiterMeUpdate,
    RecruiterProfileCreate,
    RecruiterProfileUpdate,
)
# Reuse the candidate module's avatar storage location + image validation so both
# roles share one uploads/avatars folder and one magic-byte check.
from app.services.candidate_service import (
    AVATAR_DIR,
    AVATAR_EXT,
    AVATAR_MAX_BYTES,
    _looks_like_image,
)


def get_profile_by_user(db: Session, user_id: int) -> RecruiterProfile | None:
    return (
        db.query(RecruiterProfile)
        .filter(RecruiterProfile.user_id == user_id)
        .first()
    )


def create_profile(
    db: Session, user_id: int, data: RecruiterProfileCreate
) -> RecruiterProfile:
    """Create the current user's recruiter profile. 409 if they already have one."""
    if get_profile_by_user(db, user_id):
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Profile already exists. Use PUT to update it.",
        )
    profile = RecruiterProfile(user_id=user_id, **data.model_dump(exclude_unset=True))
    db.add(profile)
    db.commit()
    db.refresh(profile)  # reload DB-generated id/timestamps
    return profile


def update_profile(
    db: Session, user_id: int, data: RecruiterProfileUpdate
) -> RecruiterProfile:
    """Update the current user's recruiter profile (partial). 404 if none yet."""
    profile = get_profile_by_user(db, user_id)
    if profile is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Profile not found. Use POST to create it first.",
        )
    for field, value in data.model_dump(exclude_unset=True).items():
        setattr(profile, field, value)
    db.commit()
    db.refresh(profile)
    return profile


# ===========================================================================
# Recruiter Dashboard & Settings upgrade (Sprint 11)
# ===========================================================================


def fallback_avatar(gender: str | None) -> str:
    """Static fallback avatar path used when no picture has been uploaded.

    Served from the frontend's /public/avatars folder; the frontend resolves the
    same mapping, so this stays a single source of truth for the API response.
    """
    g = (gender or "").strip().lower()
    if g == "male":
        return "/avatars/recruiter-male.svg"
    if g == "female":
        return "/avatars/recruiter-female.svg"
    return "/avatars/recruiter-generic.svg"


def me_payload(db: Session, user: User) -> dict:
    """Build the combined account + profile dict for GET /recruiter/me."""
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
        "position": profile.position if profile else None,
        "department": profile.department if profile else None,
        "bio": profile.bio if profile else None,
        "gender": profile.gender if profile else None,
        "profile_picture_url": profile.profile_picture_url if profile else None,
        "avatar_url": avatar,
    }


def upsert_me(db: Session, user_id: int, data: RecruiterMeUpdate) -> RecruiterProfile:
    """Create-or-update the recruiter's profile from the settings form.

    Creating requires first_name + last_name; updating is fully partial.
    """
    profile = get_profile_by_user(db, user_id)
    fields = data.model_dump(exclude_unset=True)
    if profile is None:
        if not fields.get("first_name") or not fields.get("last_name"):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="first_name and last_name are required to create your profile.",
            )
        profile = RecruiterProfile(user_id=user_id, **fields)
        db.add(profile)
    else:
        for field, value in fields.items():
            setattr(profile, field, value)
    db.commit()
    db.refresh(profile)
    return profile


def save_avatar(db: Session, user_id: int, filename: str, content: bytes) -> RecruiterProfile:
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


# --- Candidate details for a recruiter -------------------------------------

def get_candidate_for_recruiter(db: Session, recruiter_id: int, candidate_id: int) -> dict:
    """Full candidate view for the recruiter, gated to candidates who applied to
    one of the recruiter's OWN jobs. Returns 403 otherwise (privacy)."""
    # Applications this candidate made to jobs owned by this recruiter.
    apps = (
        db.query(Application)
        .join(JobOffer, Application.job_offer_id == JobOffer.id)
        .filter(
            JobOffer.recruiter_id == recruiter_id,
            Application.candidate_id == candidate_id,
        )
        .order_by(Application.created_at.desc())
        .all()
    )
    if not apps:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="This candidate has not applied to any of your jobs.",
        )

    user = db.query(User).filter(User.id == candidate_id).first()
    if user is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Candidate not found")

    profile = (
        db.query(CandidateProfile)
        .filter(CandidateProfile.user_id == candidate_id)
        .first()
    )
    cv = (
        db.query(CV)
        .filter(CV.candidate_id == candidate_id)
        .order_by(CV.created_at.desc())
        .first()
    )
    scores = {
        m.job_offer_id: m
        for m in db.query(MatchingScore)
        .filter(MatchingScore.candidate_id == candidate_id)
        .all()
    }

    full_name = None
    if profile and (profile.first_name or profile.last_name):
        full_name = " ".join(
            p for p in (profile.first_name, profile.last_name) if p
        ).strip()
    location = None
    if profile:
        location = ", ".join(p for p in (profile.city, profile.country) if p) or None
    avatar = (profile.profile_picture_url if profile else None)
    if not avatar:
        # Reuse the candidate fallback so the recruiter sees the same avatar.
        from app.services import candidate_service
        avatar = candidate_service.fallback_avatar(profile.gender if profile else None)

    applications = []
    for a in apps:
        m = scores.get(a.job_offer_id)
        applications.append(
            {
                "application_id": a.id,
                "job_id": a.job_offer_id,
                "job_title": a.job.title if a.job else "",
                "status": a.status,
                "applied_at": a.created_at,
                "match_score": m.score if m else None,
                "match_explanation": m.explanation if m else None,
            }
        )

    return {
        "candidate_id": candidate_id,
        "email": user.email,
        "first_name": profile.first_name if profile else None,
        "last_name": profile.last_name if profile else None,
        "full_name": full_name,
        "headline": profile.headline if profile else None,
        "bio": profile.bio if profile else None,
        "phone": profile.phone if profile else None,
        "country": profile.country if profile else None,
        "city": profile.city if profile else None,
        "location": location,
        "avatar_url": avatar,
        "skills": (cv.parsed_skills if cv else None) or [],
        "experience": (cv.parsed_experience if cv else None) or [],
        "cv_url": cv.file_url if cv else None,
        "applications": applications,
    }
