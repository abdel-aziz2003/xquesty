"""
app/routers/admin_settings.py
=============================
MVC ROLE: **CONTROLLER** (backend). Admin's own profile + API key settings.
  GET/PUT /admin/me/profile     my admin profile
  PUT     /admin/me/password    change own password
  POST    /admin/me/avatar      upload avatar (multipart)
  GET/POST/PUT/DELETE /admin/settings/api-keys[...]   API keys (masked)
All require the admin role.
"""

import uuid

from fastapi import APIRouter, Depends, File, Response, UploadFile
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.deps import require_role
from app.models.user import User
from app.schemas.admin_profile import AdminProfileOut, AdminProfileUpdate, PasswordChange
from app.schemas.api_key import ApiKeyCreate, ApiKeyOut, ApiKeyUpdate
from app.services import admin_profile_service as profile_svc
from app.services import api_key_service

router = APIRouter(prefix="/admin", tags=["Admin Settings"])
admin_only = require_role("admin")


@router.get("/me/profile", response_model=AdminProfileOut)
def my_profile(current: User = Depends(admin_only), db: Session = Depends(get_db)):
    return profile_svc.get_profile(db, current)


@router.put("/me/profile", response_model=AdminProfileOut)
def update_my_profile(data: AdminProfileUpdate, current: User = Depends(admin_only),
                      db: Session = Depends(get_db)):
    return profile_svc.update_profile(db, current, full_name=data.full_name, email=data.email,
                                      gender=data.gender, phone=data.phone)


@router.put("/me/password", status_code=204)
def change_my_password(data: PasswordChange, current: User = Depends(admin_only),
                       db: Session = Depends(get_db)):
    profile_svc.change_password(db, current, data.current_password, data.new_password)
    return Response(status_code=204)


@router.post("/me/avatar", response_model=AdminProfileOut)
def upload_my_avatar(file: UploadFile = File(...), current: User = Depends(admin_only),
                     db: Session = Depends(get_db)):
    return profile_svc.save_avatar(db, current, file)


# ---------- API keys ----------
@router.get("/settings/api-keys", response_model=list[ApiKeyOut])
def list_api_keys(_: User = Depends(admin_only), db: Session = Depends(get_db)):
    return api_key_service.list_keys(db)


@router.post("/settings/api-keys", response_model=ApiKeyOut, status_code=201)
def create_api_key(data: ApiKeyCreate, _: User = Depends(admin_only), db: Session = Depends(get_db)):
    return api_key_service.upsert_key(db, data.provider, data.key)


@router.put("/settings/api-keys/{key_id}", response_model=ApiKeyOut)
def update_api_key(key_id: uuid.UUID, data: ApiKeyUpdate,
                   _: User = Depends(admin_only), db: Session = Depends(get_db)):
    return api_key_service.update_key(db, key_id, data.key, data.is_active)


@router.delete("/settings/api-keys/{key_id}", status_code=204)
def delete_api_key(key_id: uuid.UUID, _: User = Depends(admin_only), db: Session = Depends(get_db)):
    api_key_service.delete_key(db, key_id)
    return Response(status_code=204)
