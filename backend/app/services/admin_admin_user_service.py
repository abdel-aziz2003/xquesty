"""
app/services/admin_admin_user_service.py
========================================
MVC ROLE: **CONTROLLER** (backend). Management of ADMIN accounts (Settings →
Admin Users). Self-protection: the current admin cannot disable or delete their
own account, and cannot change their own password here (use My Profile/Security).
"""

from fastapi import HTTPException
from sqlalchemy.orm import Session

from app.core.security import hash_password
from app.models.admin_profile import AdminProfile
from app.models.user import User, UserRole


def _admin_out(user: User, current_admin_id: int) -> dict:
    name = user.admin_profile.full_name if user.admin_profile else None
    return {
        "id": user.id,
        "email": user.email,
        "full_name": name,
        "is_active": user.is_active,
        "is_self": user.id == current_admin_id,
        "created_at": user.created_at,
    }


def list_admins(db: Session, current_admin_id: int) -> list[dict]:
    admins = (
        db.query(User)
        .filter(User.role == UserRole.ADMIN.value)
        .order_by(User.created_at.desc())
        .all()
    )
    return [_admin_out(u, current_admin_id) for u in admins]


def _get_admin(db: Session, user_id: int) -> User:
    user = db.query(User).filter(User.id == user_id).first()
    if user is None or user.role != UserRole.ADMIN.value:
        raise HTTPException(status_code=404, detail="Admin user not found")
    return user


def create_admin(db: Session, email: str, password: str, full_name: str | None,
                 current_admin_id: int) -> dict:
    if db.query(User).filter(User.email == email).first():
        raise HTTPException(status_code=409, detail="Email already registered")
    user = User(email=email, password_hash=hash_password(password),
                role=UserRole.ADMIN.value, is_active=True)
    db.add(user)
    db.flush()
    db.add(AdminProfile(user_id=user.id, full_name=full_name))
    db.commit()
    db.refresh(user)
    return _admin_out(user, current_admin_id)


def update_admin(db: Session, user_id: int, *, email=None, full_name=None,
                 current_admin_id: int) -> dict:
    user = _get_admin(db, user_id)
    if email and email != user.email:
        if db.query(User).filter(User.email == email, User.id != user_id).first():
            raise HTTPException(status_code=409, detail="Email already in use")
        user.email = email
    if full_name is not None:
        if user.admin_profile is None:
            db.add(AdminProfile(user_id=user.id, full_name=full_name))
        else:
            user.admin_profile.full_name = full_name
    db.commit()
    db.refresh(user)
    return _admin_out(user, current_admin_id)


def set_status(db: Session, user_id: int, is_active: bool, current_admin_id: int) -> dict:
    if user_id == current_admin_id and not is_active:
        raise HTTPException(status_code=400, detail="You cannot disable your own account.")
    user = _get_admin(db, user_id)
    user.is_active = is_active
    db.commit()
    db.refresh(user)
    return _admin_out(user, current_admin_id)


def delete_admin(db: Session, user_id: int, current_admin_id: int) -> None:
    if user_id == current_admin_id:
        raise HTTPException(status_code=400, detail="You cannot delete your own account.")
    user = _get_admin(db, user_id)
    db.delete(user)
    db.commit()
