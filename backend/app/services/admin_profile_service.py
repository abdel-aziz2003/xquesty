"""
app/services/admin_profile_service.py
=====================================
MVC ROLE: **CONTROLLER** (backend). The admin's OWN profile: read/update,
change password (verify current → hash new), and avatar upload (file saved under
uploads/avatars, served at /files/avatars). An AdminProfile row is auto-created.
"""

import uuid
from pathlib import Path

from fastapi import HTTPException, UploadFile
from sqlalchemy.orm import Session

from app.core.security import hash_password, verify_password
from app.models.admin_profile import AdminProfile
from app.models.user import User

# backend/uploads/avatars  (this file: backend/app/services/…)
AVATAR_DIR = Path(__file__).resolve().parents[2] / "uploads" / "avatars"
ALLOWED_EXT = {"png", "jpg", "jpeg", "webp", "gif"}
MAX_BYTES = 2 * 1024 * 1024  # 2 MB


def _ensure_profile(db: Session, user: User) -> AdminProfile:
    if user.admin_profile is None:
        profile = AdminProfile(user_id=user.id)
        db.add(profile)
        db.commit()
        db.refresh(user)
    return user.admin_profile


def _out(user: User) -> dict:
    p = user.admin_profile
    avatar_url = f"/files/avatars/{p.avatar_path}" if p and p.avatar_path else None
    return {
        "user_id": user.id,
        "email": user.email,
        "full_name": p.full_name if p else None,
        "gender": p.gender if p else None,
        "phone": p.phone if p else None,
        "avatar_url": avatar_url,
    }


def get_profile(db: Session, user: User) -> dict:
    _ensure_profile(db, user)
    return _out(user)


def update_profile(db: Session, user: User, *, full_name=None, email=None,
                   gender=None, phone=None) -> dict:
    profile = _ensure_profile(db, user)
    if email and email != user.email:
        if db.query(User).filter(User.email == email, User.id != user.id).first():
            raise HTTPException(status_code=409, detail="Email already in use")
        user.email = email
    if full_name is not None:
        profile.full_name = full_name
    if gender is not None:
        profile.gender = gender
    if phone is not None:
        profile.phone = phone
    db.commit()
    db.refresh(user)
    return _out(user)


def change_password(db: Session, user: User, current_password: str, new_password: str) -> None:
    if not verify_password(current_password, user.password_hash):
        raise HTTPException(status_code=400, detail="Current password is incorrect")
    user.password_hash = hash_password(new_password)
    db.commit()


def save_avatar(db: Session, user: User, file: UploadFile) -> dict:
    ext = (file.filename or "").rsplit(".", 1)[-1].lower() if "." in (file.filename or "") else ""
    if ext not in ALLOWED_EXT:
        raise HTTPException(status_code=400, detail="Unsupported image type (png/jpg/webp/gif)")
    data = file.file.read()
    if len(data) > MAX_BYTES:
        raise HTTPException(status_code=400, detail="Image too large (max 2MB)")
    if not data:
        raise HTTPException(status_code=400, detail="Empty file")

    AVATAR_DIR.mkdir(parents=True, exist_ok=True)
    profile = _ensure_profile(db, user)
    # Remove a previous upload to avoid orphan files.
    if profile.avatar_path:
        old = AVATAR_DIR / profile.avatar_path
        try:
            old.unlink(missing_ok=True)
        except OSError:
            pass
    fname = f"{uuid.uuid4().hex}.{ext}"
    (AVATAR_DIR / fname).write_bytes(data)
    profile.avatar_path = fname
    db.commit()
    db.refresh(user)
    return _out(user)
