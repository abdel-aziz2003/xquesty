"""
app/models/application.py
=========================
MVC ROLE: **MODEL** (backend). ORM mapping for the `applications` table — a
candidate's application to a job offer. One application per (candidate, job).

See docs/sprints/sprint-07-applications/SPRINT_ARCHITECTURE.md §3.
"""

import uuid
from datetime import datetime

from sqlalchemy import (
    DateTime, ForeignKey, Integer, String, Text, UniqueConstraint, Uuid, func,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base


class Application(Base):
    __tablename__ = "applications"
    __table_args__ = (
        UniqueConstraint("candidate_id", "job_offer_id", name="uq_application_candidate_job"),
    )

    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=uuid.uuid4)

    # Nullable since Sprint 10: a PUBLIC (anonymous) applicant has no user account.
    candidate_id: Mapped[int | None] = mapped_column(
        Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=True, index=True
    )
    job_offer_id: Mapped[uuid.UUID] = mapped_column(
        Uuid, ForeignKey("job_offers.id", ondelete="CASCADE"), nullable=False, index=True
    )

    # applied / reviewing / shortlisted / rejected / accepted
    status: Mapped[str] = mapped_column(String(20), nullable=False, default="applied")
    cover_letter: Mapped[str | None] = mapped_column(Text, nullable=True)

    # Public applications (Sprint 10) carry the applicant's name/email directly,
    # and source distinguishes "platform" (logged-in candidate) from "public".
    applicant_name: Mapped[str | None] = mapped_column(String(200), nullable=True)
    applicant_email: Mapped[str | None] = mapped_column(String(255), nullable=True)
    source: Mapped[str] = mapped_column(String(20), nullable=False, default="platform")

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False
    )

    # Read-only relationships for convenient nesting in responses.
    job = relationship("JobOffer", lazy="joined")
    candidate = relationship("User", lazy="joined")

    def __repr__(self) -> str:
        return f"<Application id={self.id} candidate={self.candidate_id} job={self.job_offer_id} status={self.status!r}>"
