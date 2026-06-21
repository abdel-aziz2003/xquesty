"""
app/models/matching.py
======================
MVC ROLE: **MODEL** (backend). ORM for `matching_scores` — a computed match
between a candidate and a job offer (rule-based in this sprint). One row per
(candidate, job). See docs/sprints/sprint-09-ai-matching/SPRINT_ARCHITECTURE.md §3.
"""

import uuid
from datetime import datetime

from sqlalchemy import (
    DateTime, Float, ForeignKey, Integer, Text, UniqueConstraint, Uuid, func,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base


class MatchingScore(Base):
    __tablename__ = "matching_scores"
    __table_args__ = (
        UniqueConstraint("candidate_id", "job_offer_id", name="uq_match_candidate_job"),
    )

    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=uuid.uuid4)
    candidate_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True
    )
    job_offer_id: Mapped[uuid.UUID] = mapped_column(
        Uuid, ForeignKey("job_offers.id", ondelete="CASCADE"), nullable=False, index=True
    )

    score: Mapped[float] = mapped_column(Float, nullable=False, default=0.0)
    skills_score: Mapped[float] = mapped_column(Float, nullable=False, default=0.0)
    experience_score: Mapped[float] = mapped_column(Float, nullable=False, default=0.0)
    education_score: Mapped[float] = mapped_column(Float, nullable=False, default=0.0)
    explanation: Mapped[str | None] = mapped_column(Text, nullable=True)

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False
    )

    job = relationship("JobOffer", lazy="joined")
    candidate = relationship("User", lazy="joined")

    def __repr__(self) -> str:
        return f"<MatchingScore candidate={self.candidate_id} job={self.job_offer_id} score={self.score}>"
