"""
app/models/user.py
==================
MVC ROLE: **MODEL** (backend). This is the persistent data structure — the
SQLAlchemy ORM class that maps Python objects to the `users` database table.
It defines *what user data looks like and how it is stored*; it contains no
HTTP or request-handling logic (that lives in the Controller layer).

The `users` table — the first real table in XQuesty.

A user has exactly one role. Roles are a Python Enum (UserRole) used for
validation, but the column itself is a plain String(20) so migrations stay
simple (no native Postgres ENUM type to manage).
"""

from datetime import datetime
from enum import Enum

from sqlalchemy import Boolean, DateTime, Integer, String, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base


class UserRole(str, Enum):
    """The three account types in XQuesty."""
    ADMIN = "admin"
    RECRUITER = "recruiter"
    CANDIDATE = "candidate"


class User(Base):
    __tablename__ = "users"

    # Primary key — auto-incrementing integer.
    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)

    # Login identifier — unique and indexed for fast lookups.
    email: Mapped[str] = mapped_column(String(255), unique=True, index=True, nullable=False)

    # bcrypt hash of the password — NEVER the raw password.
    password_hash: Mapped[str] = mapped_column(String(255), nullable=False)

    # admin / recruiter / candidate (validated by UserRole at the API layer).
    role: Mapped[str] = mapped_column(String(20), nullable=False, default=UserRole.CANDIDATE.value)

    # Lets us disable an account without deleting it.
    is_active: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)

    # Admin-control-center audit (Sprint 17): when/why an account was disabled.
    disabled_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )
    disabled_reason: Mapped[str | None] = mapped_column(String(200), nullable=True)

    # Audit timestamps — set by the database server.
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False
    )

    # One-to-one: a candidate user has at most one CandidateProfile (Sprint 3).
    # uselist=False makes it a scalar (the profile, not a list); cascade removes
    # the profile if the user is deleted.
    candidate_profile = relationship(
        "CandidateProfile",
        back_populates="user",
        uselist=False,
        cascade="all, delete-orphan",
    )

    # One-to-one: a recruiter user has at most one RecruiterProfile (Sprint 4).
    recruiter_profile = relationship(
        "RecruiterProfile",
        back_populates="user",
        uselist=False,
        cascade="all, delete-orphan",
    )

    # One-to-one: a recruiter user owns at most one CompanyProfile (Sprint 5).
    # Future job offers will belong to that company.
    company_profile = relationship(
        "CompanyProfile",
        back_populates="recruiter",
        uselist=False,
        cascade="all, delete-orphan",
    )

    # One-to-one: an admin user has at most one AdminProfile (Sprint 17).
    admin_profile = relationship(
        "AdminProfile",
        back_populates="user",
        uselist=False,
        cascade="all, delete-orphan",
    )

    def __repr__(self) -> str:
        return f"<User id={self.id} email={self.email!r} role={self.role!r}>"
