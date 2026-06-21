"""
app/routers/admin_matching.py
=============================
MVC ROLE: **CONTROLLER** (backend). Admin inspection of matching records.
  GET /admin/matching-records  with filters (score range, company, job, candidate, recruiter)
Requires the admin role.
"""

import uuid

from fastapi import APIRouter, Depends, Query, Response
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.deps import require_role
from app.models.user import User
from app.schemas.admin_matching import MatchingRecordOut
from app.services import admin_matching_service as svc
from app.services.admin_matching_service import DEFAULT_LIMIT, MAX_LIMIT

router = APIRouter(prefix="/admin", tags=["Admin Matching"])
admin_only = require_role("admin")


@router.get("/matching-records", response_model=list[MatchingRecordOut])
def matching_records(
    response: Response,
    min_score: float | None = None,
    max_score: float | None = None,
    company_id: uuid.UUID | None = None,
    job_id: uuid.UUID | None = None,
    candidate_id: int | None = None,
    recruiter_id: int | None = None,
    limit: int = Query(DEFAULT_LIMIT, ge=1, le=MAX_LIMIT),
    offset: int = Query(0, ge=0),
    _: User = Depends(admin_only),
    db: Session = Depends(get_db),
):
    rows, total = svc.list_records(db, min_score=min_score, max_score=max_score,
                                   company_id=company_id, job_id=job_id,
                                   candidate_id=candidate_id, recruiter_id=recruiter_id,
                                   limit=limit, offset=offset)
    response.headers["X-Total-Count"] = str(total)
    return rows
