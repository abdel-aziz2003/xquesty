"""
app/services/admin_user_service.py
==================================
MVC ROLE: **CONTROLLER** (backend). Admin management of NON-admin users
(candidates/recruiters). Admins are EXCLUDED from every query here — they are
managed only via admin_admin_user_service (Settings → Admin Users).
"""

from datetime import datetime, timezone

from fastapi import HTTPException
from sqlalchemy import func, or_
from sqlalchemy.orm import Session, selectinload

from app.core.security import hash_password
from app.models.candidate import CandidateProfile
from app.models.recruiter import RecruiterProfile
from app.models.user import User, UserRole
from app.services.admin_common import user_summary

NON_ADMIN_ROLES = (UserRole.CANDIDATE.value, UserRole.RECRUITER.value)

# Bound every list response so a large table can never produce a multi-MB
# payload or an unbounded query. Pages above this are clamped at the router.
DEFAULT_LIMIT = 50
MAX_LIMIT = 200


def _base_query(db: Session):
    # The core rule: admins NEVER appear in the normal users list.
    return db.query(User).filter(User.role.in_(NON_ADMIN_ROLES))


def list_users(db: Session, role: str | None = None, q: str | None = None,
               limit: int = DEFAULT_LIMIT, offset: int = 0) -> tuple[list[dict], int]:
    """Paginated, eager-loaded user list.

    Perf (Sprint 18): the previous version loaded every row then triggered three
    lazy profile loads per user inside ``user_summary`` (1 + 3N queries) and
    filtered ``q`` in Python. We now (a) eager-load the three one-to-one profiles
    with ``selectinload`` (constant ~4 queries total), (b) push the search down
    to SQL across email + profile name/headline, and (c) paginate. Returns the
    page rows plus the total match count (for the X-Total-Count header).
    """
    query = _base_query(db)
    if role in NON_ADMIN_ROLES:
        query = query.filter(User.role == role)

    if q:
        needle = f"%{q.strip().lower()}%"
        # Outer-join both profile tables so we can search names/headlines in SQL.
        query = (
            query.outerjoin(CandidateProfile, CandidateProfile.user_id == User.id)
            .outerjoin(RecruiterProfile, RecruiterProfile.user_id == User.id)
            .filter(
                or_(
                    func.lower(User.email).like(needle),
                    func.lower(CandidateProfile.first_name).like(needle),
                    func.lower(CandidateProfile.last_name).like(needle),
                    func.lower(CandidateProfile.headline).like(needle),
                    func.lower(RecruiterProfile.first_name).like(needle),
                    func.lower(RecruiterProfile.last_name).like(needle),
                    func.lower(RecruiterProfile.position).like(needle),
                )
            )
            .distinct()
        )

    total = query.order_by(None).count()
    users = (
        query.options(
            selectinload(User.candidate_profile),
            selectinload(User.recruiter_profile),
            selectinload(User.admin_profile),
        )
        .order_by(User.created_at.desc())
        .offset(offset)
        .limit(limit)
        .all()
    )
    return [user_summary(u) for u in users], total


def _get_non_admin(db: Session, user_id: int) -> User:
    user = db.query(User).filter(User.id == user_id).first()
    if user is None:
        raise HTTPException(status_code=404, detail="User not found")
    if user.role == UserRole.ADMIN.value:
        # Admins are managed via the admin-users endpoints only.
        raise HTTPException(status_code=404, detail="User not found")
    return user


def get_user(db: Session, user_id: int) -> dict:
    return user_summary(_get_non_admin(db, user_id))


def create_user(db: Session, email: str, password: str, role: str,
                first_name: str | None, last_name: str | None) -> dict:
    if role not in NON_ADMIN_ROLES:
        raise HTTPException(status_code=400, detail="Role must be candidate or recruiter")
    if db.query(User).filter(User.email == email).first():
        raise HTTPException(status_code=409, detail="Email already registered")
    user = User(email=email, password_hash=hash_password(password), role=role, is_active=True)
    db.add(user)
    db.flush()  # get user.id
    # Seed a minimal profile so the account has a name/profile row.
    if role == UserRole.CANDIDATE.value:
        db.add(CandidateProfile(user_id=user.id, first_name=first_name or "New",
                                last_name=last_name or "Candidate"))
    else:
        db.add(RecruiterProfile(user_id=user.id, first_name=first_name or "New",
                                last_name=last_name or "Recruiter"))
    db.commit()
    db.refresh(user)
    return user_summary(user)


def update_user(db: Session, user_id: int, *, email=None, first_name=None,
                last_name=None, headline=None, is_active=None) -> dict:
    user = _get_non_admin(db, user_id)
    if email and email != user.email:
        if db.query(User).filter(User.email == email, User.id != user_id).first():
            raise HTTPException(status_code=409, detail="Email already in use")
        user.email = email
    if is_active is not None:
        _apply_status(user, is_active)
    profile = user.candidate_profile or user.recruiter_profile
    if profile is not None:
        if first_name is not None:
            profile.first_name = first_name or profile.first_name
        if last_name is not None:
            profile.last_name = last_name or profile.last_name
        if headline is not None and isinstance(profile, CandidateProfile):
            profile.headline = headline
    db.commit()
    db.refresh(user)
    return user_summary(user)


def reset_password(db: Session, user_id: int, new_password: str) -> dict:
    user = _get_non_admin(db, user_id)
    user.password_hash = hash_password(new_password)
    db.commit()
    return user_summary(user)


def _apply_status(user: User, is_active: bool, reason: str | None = None) -> None:
    user.is_active = is_active
    if not is_active:
        user.disabled_at = datetime.now(timezone.utc)
        user.disabled_reason = reason
    else:
        user.disabled_at = None
        user.disabled_reason = None


def set_status(db: Session, user_id: int, is_active: bool, reason: str | None = None) -> dict:
    user = _get_non_admin(db, user_id)
    _apply_status(user, is_active, reason)
    db.commit()
    db.refresh(user)
    return user_summary(user)


def delete_user(db: Session, user_id: int) -> None:
    user = _get_non_admin(db, user_id)
    # Cascades: profiles (ORM delete-orphan) + jobs/applications/cvs/matching
    # (DB ondelete CASCADE on user_id / company_id FKs).
    db.delete(user)
    db.commit()
