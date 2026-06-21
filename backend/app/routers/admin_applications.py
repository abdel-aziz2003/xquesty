"""
app/routers/admin_applications.py
=================================
MVC ROLE: **CONTROLLER** (backend). Platform-wide applications list for the admin
Applications page.
  GET /admin/applications?q=&status=
Requires the admin role.
"""

from fastapi import APIRouter, Depends, Query, Response
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.deps import require_role
from app.models.user import User
from app.services import admin_application_service as svc
from app.services.admin_application_service import DEFAULT_LIMIT, MAX_LIMIT

router = APIRouter(prefix="/admin", tags=["Admin Applications"])
admin_only = require_role("admin")


@router.get("/applications")
def list_applications(response: Response, q: str | None = None, status: str | None = None,
                      limit: int = Query(DEFAULT_LIMIT, ge=1, le=MAX_LIMIT),
                      offset: int = Query(0, ge=0),
                      _: User = Depends(admin_only), db: Session = Depends(get_db)):
    rows, total = svc.list_all(db, q, status, limit=limit, offset=offset)
    response.headers["X-Total-Count"] = str(total)
    return rows
