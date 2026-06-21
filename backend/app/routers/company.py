"""
app/routers/company.py
======================
MVC ROLE: **CONTROLLER** (backend). A FastAPI router for the company profile — it
receives HTTP requests, enforces the auth/role guards, validates input via
schemas, delegates to the service, and shapes the response. It owns no data and
no business rules of its own.

Endpoints (mounted under /company):
  GET  /company/profile        — the current recruiter's own company
  POST /company/profile        — create the current recruiter's company
  PUT  /company/profile        — update the current recruiter's company (partial)
  GET  /company/profile/{id}   — fetch a specific company by UUID (any authed user)

Ownership is always derived from the access token (current_user.id), never from
client input, so a recruiter can only act on their own company via the own-routes.
The {id} route is readable by any authenticated user (future candidate-facing
company views on job posts).
"""

import uuid

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.deps import get_current_user, require_role
from app.models.user import User
from app.schemas.company import (
    CompanyProfileCreate,
    CompanyProfileOut,
    CompanyProfileUpdate,
)
from app.services import company_service

router = APIRouter(prefix="/company", tags=["Company"])

# Own-company routes are recruiter-only. require_role was built in Sprint 2.
recruiter_only = require_role("recruiter")


@router.get("/profile", response_model=CompanyProfileOut)
def get_my_company(
    current_user: User = Depends(recruiter_only),
    db: Session = Depends(get_db),
):
    """Return the current recruiter's company (404 if not created yet)."""
    company = company_service.get_company_by_recruiter(db, current_user.id)
    if company is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Company profile not found",
        )
    return company


@router.post(
    "/profile",
    response_model=CompanyProfileOut,
    status_code=status.HTTP_201_CREATED,
)
def create_my_company(
    data: CompanyProfileCreate,
    current_user: User = Depends(recruiter_only),
    db: Session = Depends(get_db),
):
    """Create the current recruiter's company (409 if it already exists)."""
    return company_service.create_company(db, current_user.id, data)


@router.put("/profile", response_model=CompanyProfileOut)
def update_my_company(
    data: CompanyProfileUpdate,
    current_user: User = Depends(recruiter_only),
    db: Session = Depends(get_db),
):
    """Update the current recruiter's company (404 if not created yet)."""
    return company_service.update_company(db, current_user.id, data)


@router.get("/profile/{company_id}", response_model=CompanyProfileOut)
def get_company_by_id(
    company_id: uuid.UUID,
    current_user: User = Depends(get_current_user),  # any authenticated user
    db: Session = Depends(get_db),
):
    """Fetch a specific company by its UUID (readable by any authenticated user)."""
    company = company_service.get_company_by_id(db, company_id)
    if company is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Company profile not found",
        )
    return company
