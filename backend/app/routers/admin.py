"""
app/routers/admin.py
====================
MVC ROLE: **CONTROLLER** (backend). Admin-only platform stats.
  GET /admin/stats   platform overview

Users / admin-users / jobs / companies / matching / settings moved to dedicated
routers in Sprint 17 (admin_users, admin_jobs, admin_companies, admin_matching,
admin_settings). All require the **admin** role.
"""

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.deps import require_role
from app.models.user import User
from app.schemas.admin import AdminStatsOut
from app.services import admin_service

router = APIRouter(prefix="/admin", tags=["Admin"])

admin_only = require_role("admin")


@router.get("/stats", response_model=AdminStatsOut)
def admin_stats(_: User = Depends(admin_only), db: Session = Depends(get_db)):
    """Platform-wide counts."""
    return admin_service.stats(db)
