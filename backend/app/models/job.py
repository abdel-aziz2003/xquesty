"""
app/models/job.py
=================
MVC ROLE: **MODEL** (backend). The SQLAlchemy ORM class mapping Python objects to
the `job_offers` table. A job offer belongs to a **company** (the entity created
in Sprint 5) and is owned by the **recruiter** who created it. No HTTP or UI
logic lives here.

See docs/sprints/sprint-06-job-offers/SPRINT_ARCHITECTURE.md §3.
"""

import uuid
from datetime import datetime

from sqlalchemy import (
    Boolean, DateTime, ForeignKey, Integer, JSON, String, Text, Uuid, func,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base


class JobOffer(Base):
    __tablename__ = "job_offers"

    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=uuid.uuid4)

    # The company this job belongs to (Sprint 5). CASCADE: deleting the company
    # removes its jobs. Indexed for "list jobs for this company".
    company_id: Mapped[uuid.UUID] = mapped_column(
        Uuid,
        ForeignKey("company_profiles.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )

    # The recruiter (user) who owns/manages this job. CASCADE on user delete.
    recruiter_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )

    title: Mapped[str] = mapped_column(String(200), nullable=False)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    location: Mapped[str | None] = mapped_column(String(200), nullable=True)
    employment_type: Mapped[str | None] = mapped_column(String(50), nullable=True)
    experience_level: Mapped[str | None] = mapped_column(String(50), nullable=True)
    salary_min: Mapped[int | None] = mapped_column(Integer, nullable=True)
    salary_max: Mapped[int | None] = mapped_column(Integer, nullable=True)
    # A list of skill strings, stored as JSON (portable across Postgres/SQLite).
    required_skills: Mapped[list | None] = mapped_column(JSON, nullable=True)
    # draft / open / closed / archived
    status: Mapped[str] = mapped_column(String(20), nullable=False, default="draft")

    # Soft "disable" toggle — a disabled job stays in the recruiter's list but is
    # hidden from the public link / candidate search without changing its status.
    is_active: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    # When set, the job has been archived/removed (kept for history, hidden from
    # active views). status is also moved to "archived".
    archived_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False
    )

    company = relationship("CompanyProfile", back_populates="jobs")

    def __repr__(self) -> str:
        return f"<JobOffer id={self.id} title={self.title!r} status={self.status!r}>"
