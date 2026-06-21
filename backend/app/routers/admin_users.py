"""
app/routers/admin_users.py
==========================
MVC ROLE: **CONTROLLER** (backend). Admin management of users.
  /admin/users         NON-admin users only (candidates/recruiters)
  /admin/admin-users   admin accounts only (Settings → Admin Users)
All require the admin role. Admins NEVER appear under /admin/users.
"""

from fastapi import APIRouter, Depends, Query, Response
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.deps import require_role
from app.models.user import User
from app.schemas.admin_user import (
    AdminUserCreate, AdminUserOut, AdminUserUpdate, PasswordReset,
    StatusUpdate, UserAdminCreate, UserAdminOut, UserAdminUpdate,
)
from app.services import admin_admin_user_service as admins_svc
from app.services import admin_user_service as users_svc
from app.services.admin_user_service import DEFAULT_LIMIT, MAX_LIMIT

router = APIRouter(prefix="/admin", tags=["Admin Users"])
admin_only = require_role("admin")


# ---------- Non-admin users ----------
@router.get("/users", response_model=list[UserAdminOut])
def list_users(response: Response, role: str | None = None, q: str | None = None,
               limit: int = Query(DEFAULT_LIMIT, ge=1, le=MAX_LIMIT),
               offset: int = Query(0, ge=0),
               _: User = Depends(admin_only), db: Session = Depends(get_db)):
    """Candidates/recruiters only. Optional ?role= and ?q= (name/email/headline).

    Paginated (?limit, ?offset); the total match count is returned in the
    ``X-Total-Count`` response header so the client can render a pager.
    """
    rows, total = users_svc.list_users(db, role, q, limit=limit, offset=offset)
    response.headers["X-Total-Count"] = str(total)
    return rows


@router.post("/users", response_model=UserAdminOut, status_code=201)
def create_user(data: UserAdminCreate, _: User = Depends(admin_only), db: Session = Depends(get_db)):
    return users_svc.create_user(db, data.email, data.password, data.role,
                                 data.first_name, data.last_name)


@router.get("/users/{user_id}", response_model=UserAdminOut)
def get_user(user_id: int, _: User = Depends(admin_only), db: Session = Depends(get_db)):
    return users_svc.get_user(db, user_id)


@router.put("/users/{user_id}", response_model=UserAdminOut)
def update_user(user_id: int, data: UserAdminUpdate,
                _: User = Depends(admin_only), db: Session = Depends(get_db)):
    return users_svc.update_user(db, user_id, email=data.email, first_name=data.first_name,
                                 last_name=data.last_name, headline=data.headline,
                                 is_active=data.is_active)


@router.put("/users/{user_id}/status", response_model=UserAdminOut)
def set_user_status(user_id: int, data: StatusUpdate,
                    _: User = Depends(admin_only), db: Session = Depends(get_db)):
    return users_svc.set_status(db, user_id, data.is_active, data.reason)


@router.put("/users/{user_id}/password", response_model=UserAdminOut)
def reset_user_password(user_id: int, data: PasswordReset,
                        _: User = Depends(admin_only), db: Session = Depends(get_db)):
    return users_svc.reset_password(db, user_id, data.new_password)


@router.delete("/users/{user_id}", status_code=204)
def delete_user(user_id: int, _: User = Depends(admin_only), db: Session = Depends(get_db)):
    users_svc.delete_user(db, user_id)
    return Response(status_code=204)


# ---------- Admin users ----------
@router.get("/admin-users", response_model=list[AdminUserOut])
def list_admins(current: User = Depends(admin_only), db: Session = Depends(get_db)):
    return admins_svc.list_admins(db, current.id)


@router.post("/admin-users", response_model=AdminUserOut, status_code=201)
def create_admin(data: AdminUserCreate, current: User = Depends(admin_only), db: Session = Depends(get_db)):
    return admins_svc.create_admin(db, data.email, data.password, data.full_name, current.id)


@router.put("/admin-users/{user_id}", response_model=AdminUserOut)
def update_admin(user_id: int, data: AdminUserUpdate,
                 current: User = Depends(admin_only), db: Session = Depends(get_db)):
    return admins_svc.update_admin(db, user_id, email=data.email,
                                   full_name=data.full_name, current_admin_id=current.id)


@router.put("/admin-users/{user_id}/status", response_model=AdminUserOut)
def set_admin_status(user_id: int, data: StatusUpdate,
                     current: User = Depends(admin_only), db: Session = Depends(get_db)):
    return admins_svc.set_status(db, user_id, data.is_active, current.id)


@router.delete("/admin-users/{user_id}", status_code=204)
def delete_admin(user_id: int, current: User = Depends(admin_only), db: Session = Depends(get_db)):
    admins_svc.delete_admin(db, user_id, current.id)
    return Response(status_code=204)
