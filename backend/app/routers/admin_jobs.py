"""
app/routers/admin_jobs.py
=========================
MVC ROLE: **CONTROLLER** (backend). Admin full control over jobs.
  GET    /admin/jobs                 list/search/filter
  GET    /admin/jobs/{id}            detail (company + recruiter)
  PUT    /admin/jobs/{id}            edit
  DELETE /admin/jobs/{id}            delete (cascades)
  GET    /admin/jobs/{id}/applications
  GET    /admin/jobs/{id}/matching
All require the admin role.
"""

import uuid

from fastapi import APIRouter, Depends, Query, Response
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.deps import require_role
from app.models.user import User
from app.schemas.admin_job import (
    AdminJobDetail, AdminJobOut, AdminJobUpdate, JobApplicantOut, JobMatchingOut,
)
from app.services import admin_job_service as svc
from app.services.admin_job_service import DEFAULT_LIMIT, MAX_LIMIT

router = APIRouter(prefix="/admin/jobs", tags=["Admin Jobs"])
admin_only = require_role("admin")


@router.get("", response_model=list[AdminJobOut])
def list_jobs(response: Response, q: str | None = None, status: str | None = None,
              company_id: uuid.UUID | None = None, recruiter_id: int | None = None,
              limit: int = Query(DEFAULT_LIMIT, ge=1, le=MAX_LIMIT),
              offset: int = Query(0, ge=0),
              _: User = Depends(admin_only), db: Session = Depends(get_db)):
    rows, total = svc.list_jobs(db, q, status, company_id, recruiter_id,
                                limit=limit, offset=offset)
    response.headers["X-Total-Count"] = str(total)
    return rows


@router.get("/{job_id}", response_model=AdminJobDetail)
def get_job(job_id: uuid.UUID, _: User = Depends(admin_only), db: Session = Depends(get_db)):
    return svc.get_job(db, job_id)


@router.put("/{job_id}", response_model=AdminJobDetail)
def update_job(job_id: uuid.UUID, data: AdminJobUpdate,
               _: User = Depends(admin_only), db: Session = Depends(get_db)):
    return svc.update_job(db, job_id, data.model_dump(exclude_unset=True))


@router.delete("/{job_id}", status_code=204)
def delete_job(job_id: uuid.UUID, _: User = Depends(admin_only), db: Session = Depends(get_db)):
    svc.delete_job(db, job_id)
    return Response(status_code=204)


@router.get("/{job_id}/applications", response_model=list[JobApplicantOut])
def job_applications(job_id: uuid.UUID, _: User = Depends(admin_only), db: Session = Depends(get_db)):
    return svc.job_applications(db, job_id)


@router.get("/{job_id}/matching", response_model=list[JobMatchingOut])
def job_matching(job_id: uuid.UUID, _: User = Depends(admin_only), db: Session = Depends(get_db)):
    return svc.job_matching(db, job_id)
