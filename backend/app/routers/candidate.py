"""
app/routers/candidate.py
========================
MVC ROLE: **CONTROLLER** (backend). A FastAPI router for the candidate profile —
it receives HTTP requests, enforces the auth/role guards, validates input via
schemas, delegates to the service, and shapes the response. It owns no data and
no business rules of its own.

Endpoints (mounted under /candidate):
  GET  /candidate/profile        — the current candidate's own profile
  POST /candidate/profile        — create the current candidate's profile
  PUT  /candidate/profile        — update the current candidate's profile
  GET  /candidate/profile/{id}   — fetch a specific profile by UUID

Ownership is always derived from the access token (current_user.id), never from
client input, so a candidate can only act on their own profile via the own-routes.
"""

import uuid

from fastapi import APIRouter, Depends, File, HTTPException, Query, UploadFile, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.deps import get_current_user, require_role
from app.models.user import User
from app.schemas.candidate import (
    CandidateJobOut,
    CandidateMeOut,
    CandidateMeUpdate,
    CandidateProfileCreate,
    CandidateProfileOut,
    CandidateProfileUpdate,
    EmailChange,
    PasswordChange,
    RecommendedJobsPage,
)
from app.schemas.user import UserOut
from app.services import candidate_service

router = APIRouter(prefix="/candidate", tags=["Candidate"])

# Own-profile routes are candidate-only. require_role was built in Sprint 2.
candidate_only = require_role("candidate")


@router.get("/profile", response_model=CandidateProfileOut)
def get_my_profile(
    current_user: User = Depends(candidate_only),
    db: Session = Depends(get_db),
):
    """Return the current candidate's profile (404 if not created yet)."""
    profile = candidate_service.get_profile_by_user(db, current_user.id)
    if profile is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Profile not found",
        )
    return profile


@router.post(
    "/profile",
    response_model=CandidateProfileOut,
    status_code=status.HTTP_201_CREATED,
)
def create_my_profile(
    data: CandidateProfileCreate,
    current_user: User = Depends(candidate_only),
    db: Session = Depends(get_db),
):
    """Create the current candidate's profile (409 if it already exists)."""
    return candidate_service.create_profile(db, current_user.id, data)


@router.put("/profile", response_model=CandidateProfileOut)
def update_my_profile(
    data: CandidateProfileUpdate,
    current_user: User = Depends(candidate_only),
    db: Session = Depends(get_db),
):
    """Update the current candidate's profile (404 if not created yet)."""
    return candidate_service.update_profile(db, current_user.id, data)


# ---------------------------------------------------------------------------
# Sprint 12 — Candidate Dashboard & Settings upgrade
# ---------------------------------------------------------------------------
# Self-service "/me" routes power the candidate settings page (profile, account
# email, security password) and the avatar upload. Recommended-jobs + job
# details serve the search and the full job view. All are candidate-only.


@router.get("/me", response_model=CandidateMeOut)
def get_me(
    current_user: User = Depends(candidate_only),
    db: Session = Depends(get_db),
):
    """Combined account + profile for the settings page (profile may be empty)."""
    return candidate_service.me_payload(db, current_user)


@router.put("/me", response_model=CandidateMeOut)
def update_me(
    data: CandidateMeUpdate,
    current_user: User = Depends(candidate_only),
    db: Session = Depends(get_db),
):
    """Upsert the candidate's profile fields (My Profile tab)."""
    candidate_service.upsert_me(db, current_user.id, data)
    return candidate_service.me_payload(db, current_user)


@router.post("/me/avatar", response_model=CandidateMeOut)
async def upload_avatar(
    file: UploadFile = File(...),
    current_user: User = Depends(candidate_only),
    db: Session = Depends(get_db),
):
    """Upload a profile picture (PNG/JPG/JPEG/WEBP, max 2MB); validated server-side."""
    content = await file.read()
    candidate_service.save_avatar(db, current_user.id, file.filename, content)
    return candidate_service.me_payload(db, current_user)


@router.put("/me/email", response_model=UserOut)
def change_email(
    data: EmailChange,
    current_user: User = Depends(candidate_only),
    db: Session = Depends(get_db),
):
    """Change the login email (Account tab). Re-auth with current password."""
    return candidate_service.change_email(db, current_user, data.new_email, data.current_password)


@router.put("/me/password", status_code=status.HTTP_204_NO_CONTENT)
def change_password(
    data: PasswordChange,
    current_user: User = Depends(candidate_only),
    db: Session = Depends(get_db),
):
    """Change the password (Security tab). New password is bcrypt-hashed."""
    candidate_service.change_password(db, current_user, data.current_password, data.new_password)
    return None


@router.get("/recommended-jobs", response_model=RecommendedJobsPage)
def recommended_jobs(
    search: str | None = Query(default=None, description="title / company / location / skills / description"),
    location: str | None = Query(default=None),
    skills: str | None = Query(default=None, description="comma-separated; any-match"),
    page: int = Query(default=1, ge=1),
    limit: int = Query(default=10, ge=1, le=50),
    current_user: User = Depends(candidate_only),
    db: Session = Depends(get_db),
):
    """Search OPEN jobs ranked by the candidate's live match score (paginated)."""
    return candidate_service.list_recommended_jobs(
        db, current_user.id, search=search, location=location, skills=skills,
        page=page, limit=limit,
    )


@router.get("/jobs/{job_id}", response_model=CandidateJobOut)
def job_details(
    job_id: uuid.UUID,
    current_user: User = Depends(candidate_only),
    db: Session = Depends(get_db),
):
    """Full job details for a candidate: company info + match + applied flag."""
    return candidate_service.get_job_for_candidate(db, current_user.id, job_id)


@router.get("/profile/{profile_id}", response_model=CandidateProfileOut)
def get_profile_by_id(
    profile_id: uuid.UUID,
    current_user: User = Depends(get_current_user),  # any authenticated user
    db: Session = Depends(get_db),
):
    """Fetch a specific profile by its UUID (readable by any authenticated user)."""
    profile = candidate_service.get_profile_by_id(db, profile_id)
    if profile is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Profile not found",
        )
    return profile
