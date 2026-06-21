"""
app/routers/admin_companies.py
==============================
MVC ROLE: **CONTROLLER** (backend). Admin full control over companies.
  GET    /admin/companies                 list/search
  GET    /admin/companies/{id}            detail (owner + counts)
  PUT    /admin/companies/{id}            edit
  DELETE /admin/companies/{id}            delete (cascades jobs/apps/matching)
  GET    /admin/companies/{id}/jobs
  GET    /admin/companies/{id}/applications
  GET    /admin/companies/{id}/matching
All require the admin role.
"""

import uuid

from fastapi import APIRouter, Depends, Query, Response
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.deps import require_role
from app.models.user import User
from app.schemas.admin_company import CompanyAdminDetail, CompanyAdminOut, CompanyAdminUpdate
from app.services import admin_company_service as svc
from app.services.admin_company_service import DEFAULT_LIMIT, MAX_LIMIT

router = APIRouter(prefix="/admin/companies", tags=["Admin Companies"])
admin_only = require_role("admin")


@router.get("", response_model=list[CompanyAdminOut])
def list_companies(response: Response, q: str | None = None,
                   limit: int = Query(DEFAULT_LIMIT, ge=1, le=MAX_LIMIT),
                   offset: int = Query(0, ge=0),
                   _: User = Depends(admin_only), db: Session = Depends(get_db)):
    rows, total = svc.list_companies(db, q, limit=limit, offset=offset)
    response.headers["X-Total-Count"] = str(total)
    return rows


@router.get("/{company_id}", response_model=CompanyAdminDetail)
def get_company(company_id: uuid.UUID, _: User = Depends(admin_only), db: Session = Depends(get_db)):
    return svc.get_company(db, company_id)


@router.put("/{company_id}", response_model=CompanyAdminDetail)
def update_company(company_id: uuid.UUID, data: CompanyAdminUpdate,
                   _: User = Depends(admin_only), db: Session = Depends(get_db)):
    return svc.update_company(db, company_id, data.model_dump(exclude_unset=True))


@router.delete("/{company_id}", status_code=204)
def delete_company(company_id: uuid.UUID, _: User = Depends(admin_only), db: Session = Depends(get_db)):
    svc.delete_company(db, company_id)
    return Response(status_code=204)


@router.get("/{company_id}/jobs")
def company_jobs(company_id: uuid.UUID, _: User = Depends(admin_only), db: Session = Depends(get_db)):
    return svc.company_jobs(db, company_id)


@router.get("/{company_id}/applications")
def company_applications(company_id: uuid.UUID, _: User = Depends(admin_only), db: Session = Depends(get_db)):
    return svc.company_applications(db, company_id)


@router.get("/{company_id}/matching")
def company_matching(company_id: uuid.UUID, _: User = Depends(admin_only), db: Session = Depends(get_db)):
    return svc.company_matching(db, company_id)
