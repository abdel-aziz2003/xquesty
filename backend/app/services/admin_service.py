"""
app/services/admin_service.py
=============================
MVC ROLE: **CONTROLLER** (backend, business logic) for the admin panel: platform
stats, user listing + activation, and platform-wide job/company listings.
"""

from fastapi import HTTPException
from sqlalchemy.orm import Session

from app.models.application import Application
from app.models.company import CompanyProfile
from app.models.interview import Interview
from app.models.job import JobOffer
from app.models.user import User


def stats(db: Session) -> dict:
    def users_with(role):
        return db.query(User).filter(User.role == role).count()

    return {
        "total_users": db.query(User).count(),
        "candidates": users_with("candidate"),
        "recruiters": users_with("recruiter"),
        "admins": users_with("admin"),
        "companies": db.query(CompanyProfile).count(),
        "jobs": db.query(JobOffer).count(),
        "open_jobs": db.query(JobOffer).filter(JobOffer.status == "open").count(),
        "applications": db.query(Application).count(),
        "interviews": db.query(Interview).count(),
    }


def list_users(db: Session, role: str | None = None) -> list[User]:
    q = db.query(User)
    if role:
        q = q.filter(User.role == role)
    return q.order_by(User.created_at.desc()).all()


def set_user_status(db: Session, user_id: int, is_active: bool, admin_id: int) -> User:
    user = db.query(User).filter(User.id == user_id).first()
    if user is None:
        raise HTTPException(status_code=404, detail="User not found")
    if user.id == admin_id and not is_active:
        raise HTTPException(status_code=400, detail="You cannot disable your own admin account.")
    user.is_active = is_active
    db.commit()
    db.refresh(user)
    return user


def list_jobs(db: Session) -> list[JobOffer]:
    return db.query(JobOffer).order_by(JobOffer.created_at.desc()).all()


def list_companies(db: Session) -> list[CompanyProfile]:
    return db.query(CompanyProfile).order_by(CompanyProfile.created_at.desc()).all()
