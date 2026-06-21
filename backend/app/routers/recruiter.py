"""
app/routers/recruiter.py
========================
MVC ROLE: **CONTROLLER** (backend). A FastAPI router for the recruiter profile —
it receives HTTP requests, enforces the auth/role guards, validates input via
schemas, delegates to the service, and shapes the response. It owns no data and
no business rules of its own.

Endpoints (mounted under /recruiter):
  GET  /recruiter/profile   — the current recruiter's own profile
  POST /recruiter/profile   — create the current recruiter's profile
  PUT  /recruiter/profile   — update the current recruiter's profile

Ownership is always derived from the access token (current_user.id), never from
client input.
"""

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.deps import require_role
from app.models.user import User
from app.schemas.recruiter import (
    EmailChange,
    PasswordChange,
    RecruiterCandidateDetailOut,
    RecruiterMeOut,
    RecruiterMeUpdate,
    RecruiterProfileCreate,
    RecruiterProfileOut,
    RecruiterProfileUpdate,
)
from app.schemas.user import UserOut
from app.services import recruiter_service

router = APIRouter(prefix="/recruiter", tags=["Recruiter"])

# Own-profile routes are recruiter-only. require_role was built in Sprint 2.
recruiter_only = require_role("recruiter")


@router.get("/profile", response_model=RecruiterProfileOut)
def get_my_profile(
    current_user: User = Depends(recruiter_only),
    db: Session = Depends(get_db),
):
    """Return the current recruiter's profile (404 if not created yet)."""
    profile = recruiter_service.get_profile_by_user(db, current_user.id)
    if profile is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Profile not found",
        )
    return profile


@router.post(
    "/profile",
    response_model=RecruiterProfileOut,
    status_code=status.HTTP_201_CREATED,
)
def create_my_profile(
    data: RecruiterProfileCreate,
    current_user: User = Depends(recruiter_only),
    db: Session = Depends(get_db),
):
    """Create the current recruiter's profile (409 if it already exists)."""
    return recruiter_service.create_profile(db, current_user.id, data)


@router.put("/profile", response_model=RecruiterProfileOut)
def update_my_profile(
    data: RecruiterProfileUpdate,
    current_user: User = Depends(recruiter_only),
    db: Session = Depends(get_db),
):
    """Update the current recruiter's profile (404 if not created yet)."""
    return recruiter_service.update_profile(db, current_user.id, data)


# ---------------------------------------------------------------------------
# Recruiter Dashboard & Settings upgrade (Sprint 11)
# ---------------------------------------------------------------------------
# Self-service "/me" routes power the recruiter settings page (My Profile,
# Account email, Security password) and the avatar upload. The candidate-details
# route lets a recruiter inspect a candidate who applied to one of their jobs.


@router.get("/me", response_model=RecruiterMeOut)
def get_me(
    current_user: User = Depends(recruiter_only),
    db: Session = Depends(get_db),
):
    """Combined account + profile for the settings page (profile may be empty)."""
    return recruiter_service.me_payload(db, current_user)


@router.put("/me", response_model=RecruiterMeOut)
def update_me(
    data: RecruiterMeUpdate,
    current_user: User = Depends(recruiter_only),
    db: Session = Depends(get_db),
):
    """Upsert the recruiter's profile fields (My Profile tab)."""
    recruiter_service.upsert_me(db, current_user.id, data)
    return recruiter_service.me_payload(db, current_user)


@router.post("/me/avatar", response_model=RecruiterMeOut)
async def upload_avatar(
    file: UploadFile = File(...),
    current_user: User = Depends(recruiter_only),
    db: Session = Depends(get_db),
):
    """Upload a profile picture (PNG/JPG/JPEG/WEBP, max 2MB); validated server-side."""
    content = await file.read()
    recruiter_service.save_avatar(db, current_user.id, file.filename, content)
    return recruiter_service.me_payload(db, current_user)


@router.put("/me/email", response_model=UserOut)
def change_email(
    data: EmailChange,
    current_user: User = Depends(recruiter_only),
    db: Session = Depends(get_db),
):
    """Change the login email (Account tab). Re-auth with current password."""
    return recruiter_service.change_email(db, current_user, data.new_email, data.current_password)


@router.put("/me/password", status_code=status.HTTP_204_NO_CONTENT)
def change_password(
    data: PasswordChange,
    current_user: User = Depends(recruiter_only),
    db: Session = Depends(get_db),
):
    """Change the password (Security tab). New password is bcrypt-hashed."""
    recruiter_service.change_password(db, current_user, data.current_password, data.new_password)
    return None


@router.get("/candidates/{candidate_id}", response_model=RecruiterCandidateDetailOut)
def candidate_details(
    candidate_id: int,
    current_user: User = Depends(recruiter_only),
    db: Session = Depends(get_db),
):
    """Full details for a candidate who applied to one of the recruiter's jobs
    (403 if they never applied to your jobs)."""
    return recruiter_service.get_candidate_for_recruiter(db, current_user.id, candidate_id)
