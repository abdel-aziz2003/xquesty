"""
app/models/company.py
=====================
MVC ROLE: **MODEL** (backend). The SQLAlchemy ORM class that maps Python objects
to the `company_profiles` table — the persistent data structure for a company.
It describes *what company data is and how it is stored*; it contains no HTTP or
UI logic.

A company is its own table, owned one-to-one by a recruiter `users` row, so the
organisation is a first-class entity. Its UUID `id` is what future job offers
(Sprint 6) will reference (`jobs.company_id -> company_profiles.id`).
See docs/sprints/sprint-05-company-module/SPRINT_ARCHITECTURE.md §3.
"""

import uuid
from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, Integer, String, Text, Uuid, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base


class CompanyProfile(Base):
    __tablename__ = "company_profiles"

    # Company's own identifier — a non-sequential UUID. Chosen so future jobs can
    # FK to it without leaking how many companies exist.
    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=uuid.uuid4)

    # One-to-one link to the owning recruiter account. UNIQUE enforces "one
    # company per recruiter"; CASCADE removes the company if the user is deleted.
    # Indexed because the most common lookup is "find the company for this
    # recruiter_id".
    recruiter_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("users.id", ondelete="CASCADE"),
        unique=True,
        nullable=False,
        index=True,
    )

    # Required identity field.
    company_name: Mapped[str] = mapped_column(String(200), nullable=False)

    # Optional company details — fill early, complete later.
    industry: Mapped[str | None] = mapped_column(String(100), nullable=True)
    website: Mapped[str | None] = mapped_column(String(500), nullable=True)
    location: Mapped[str | None] = mapped_column(String(200), nullable=True)
    company_size: Mapped[str | None] = mapped_column(String(50), nullable=True)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    logo_url: Mapped[str | None] = mapped_column(String(500), nullable=True)
    linkedin_url: Mapped[str | None] = mapped_column(String(500), nullable=True)

    # Audit timestamps — set by the database server.
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False
    )

    # Back-reference to the owning recruiter User (one-to-one).
    recruiter = relationship("User", back_populates="company_profile")

    # One-to-many: a company has many job offers (Sprint 6).
    jobs = relationship(
        "JobOffer", back_populates="company", cascade="all, delete-orphan"
    )

    def __repr__(self) -> str:
        return f"<CompanyProfile id={self.id} recruiter_id={self.recruiter_id} name={self.company_name!r}>"
