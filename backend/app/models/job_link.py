"""
app/models/job_link.py
======================
MVC ROLE: **MODEL** (backend). ORM for `job_offer_links` — a shareable public
slug for a job offer. One link per job. See
docs/sprints/sprint-10-public-links/SPRINT_ARCHITECTURE.md §3.
"""

import uuid
from datetime import datetime

from sqlalchemy import Boolean, DateTime, ForeignKey, String, Uuid, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base


class JobOfferLink(Base):
    __tablename__ = "job_offer_links"

    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=uuid.uuid4)
    job_offer_id: Mapped[uuid.UUID] = mapped_column(
        Uuid, ForeignKey("job_offers.id", ondelete="CASCADE"),
        unique=True, nullable=False, index=True,
    )
    slug: Mapped[str] = mapped_column(String(32), unique=True, nullable=False, index=True)
    is_active: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )
    # Set whenever the recruiter regenerates the slug (Sprint 10 upgrade) — the
    # old link stops resolving and a fresh slug is issued.
    regenerated_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )

    job = relationship("JobOffer", lazy="joined")

    def __repr__(self) -> str:
        return f"<JobOfferLink slug={self.slug!r} job={self.job_offer_id}>"
