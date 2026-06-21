"""
app/routers/public.py
=====================
MVC ROLE: **CONTROLLER** (backend). Two routers:
  - link router (recruiter, authed): POST /jobs/{id}/public-link
  - public router (NO auth):         GET  /public/jobs/{slug}
                                     POST /public/jobs/{slug}/apply
"""

import uuid

from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.deps import require_role
from app.models.user import User
from app.schemas.public import JobLinkOut, PublicApplicationCreate, PublicJobOut
from app.services import public_service

# Recruiter-authenticated link creation lives under /jobs (Sprint 6 prefix family).
link_router = APIRouter(prefix="/jobs", tags=["Jobs"])
recruiter_only = require_role("recruiter")


@link_router.post("/{job_id}/public-link", response_model=JobLinkOut)
def create_public_link(
    job_id: uuid.UUID,
    current_user: User = Depends(recruiter_only),
    db: Session = Depends(get_db),
):
    """Create (or fetch) the shareable public link for an owned job."""
    link = public_service.create_or_get_link(db, job_id, current_user.id)
    return JobLinkOut(
        slug=link.slug, is_active=link.is_active,
        path=f"/public/jobs/{link.slug}", regenerated_at=link.regenerated_at,
    )


@link_router.put("/{job_id}/public-link/regenerate", response_model=JobLinkOut)
def regenerate_public_link(
    job_id: uuid.UUID,
    current_user: User = Depends(recruiter_only),
    db: Session = Depends(get_db),
):
    """Issue a fresh slug for an owned job's public link (old link stops working)."""
    link = public_service.regenerate_link(db, job_id, current_user.id)
    return JobLinkOut(
        slug=link.slug, is_active=link.is_active,
        path=f"/public/jobs/{link.slug}", regenerated_at=link.regenerated_at,
    )


# Public, unauthenticated endpoints.
public_router = APIRouter(prefix="/public", tags=["Public"])


@public_router.get("/jobs/{slug}", response_model=PublicJobOut)
def public_job(slug: str, db: Session = Depends(get_db)):
    """Public, sanitized view of a job by its share slug."""
    return public_service.get_public_job(db, slug)


@public_router.post("/jobs/{slug}/apply", status_code=status.HTTP_201_CREATED)
def public_apply(slug: str, data: PublicApplicationCreate, db: Session = Depends(get_db)):
    """Anonymous application from the public page (no account needed)."""
    app = public_service.public_apply(db, slug, data.name, data.email, data.cover_letter)
    return {"ok": True, "application_id": str(app.id)}
