"""
app/services/company_service.py
===============================
MVC ROLE: **CONTROLLER** (backend, business-logic layer). The company-profile
logic the router delegates to: lookups, the "one company per recruiter" rule
(409), the "no company yet" rule (404), and persistence. It sits between the
router's HTTP layer and the Model (ORM), keeping the router thin.

  * get_company_by_recruiter — find the current recruiter's company (or None)
  * get_company_by_id        — fetch a company by its UUID (or None)
  * create_company           — 409 if one already exists, else INSERT
  * update_company           — 404 if none, else apply provided fields + save
"""

import uuid

from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.models.company import CompanyProfile
from app.schemas.company import CompanyProfileCreate, CompanyProfileUpdate


def get_company_by_recruiter(db: Session, recruiter_id: int) -> CompanyProfile | None:
    return (
        db.query(CompanyProfile)
        .filter(CompanyProfile.recruiter_id == recruiter_id)
        .first()
    )


def get_company_by_id(db: Session, company_id: uuid.UUID) -> CompanyProfile | None:
    return (
        db.query(CompanyProfile)
        .filter(CompanyProfile.id == company_id)
        .first()
    )


def create_company(
    db: Session, recruiter_id: int, data: CompanyProfileCreate
) -> CompanyProfile:
    """Create the current recruiter's company. 409 if they already have one."""
    if get_company_by_recruiter(db, recruiter_id):
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Company profile already exists. Use PUT to update it.",
        )
    company = CompanyProfile(
        recruiter_id=recruiter_id, **data.model_dump(exclude_unset=True)
    )
    db.add(company)
    db.commit()
    db.refresh(company)  # reload DB-generated id/timestamps
    return company


def update_company(
    db: Session, recruiter_id: int, data: CompanyProfileUpdate
) -> CompanyProfile:
    """Update the current recruiter's company (partial). 404 if none yet."""
    company = get_company_by_recruiter(db, recruiter_id)
    if company is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Company profile not found. Use POST to create it first.",
        )
    for field, value in data.model_dump(exclude_unset=True).items():
        setattr(company, field, value)
    db.commit()
    db.refresh(company)
    return company
