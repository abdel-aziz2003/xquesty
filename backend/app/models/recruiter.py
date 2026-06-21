"""
app/models/recruiter.py
=======================
MVC ROLE: **MODEL** (backend). The SQLAlchemy ORM class that maps Python objects
to the `recruiter_profiles` table — the persistent data structure for a
recruiter's profile. It describes *what recruiter data is and how it is stored*;
it contains no HTTP or UI logic.

Like the candidate profile, a recruiter profile is its own table (one-to-one with
`users`) so the identity table stays small and role-specific data is isolated.
See docs/sprints/sprint-04-recruiter-module/SPRINT_ARCHITECTURE.md §3.
"""

import uuid
from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, Integer, String, Text, Uuid, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base


class RecruiterProfile(Base):
    __tablename__ = "recruiter_profiles"

    # Profile's own identifier — a non-sequential UUID (safe to expose in links).
    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=uuid.uuid4)

    # One-to-one link to the owning account. UNIQUE enforces "one profile per
    # user"; CASCADE removes the profile if the user is deleted. Indexed because
    # the most common lookup is "find the profile for this user_id".
    user_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("users.id", ondelete="CASCADE"),
        unique=True,
        nullable=False,
        index=True,
    )

    # Required identity fields.
    first_name: Mapped[str] = mapped_column(String(100), nullable=False)
    last_name: Mapped[str] = mapped_column(String(100), nullable=False)

    # Optional recruiter details — fill early, complete later.
    phone: Mapped[str | None] = mapped_column(String(20), nullable=True)
    position: Mapped[str | None] = mapped_column(String(150), nullable=True)
    department: Mapped[str | None] = mapped_column(String(150), nullable=True)
    bio: Mapped[str | None] = mapped_column(Text, nullable=True)

    # Uploaded profile picture (an /files/... upload path or an http(s) URL).
    # When empty, the API/frontend fall back to a gender-based default avatar.
    # Mirrors the candidate profile (Sprint 12) so both roles share avatar logic.
    profile_picture_url: Mapped[str | None] = mapped_column(String(500), nullable=True)
    # Drives the fallback avatar (male / female / generic) when no picture is set.
    gender: Mapped[str | None] = mapped_column(String(20), nullable=True)

    # Audit timestamps — set by the database server.
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False
    )

    # Back-reference to the owning User (one-to-one).
    user = relationship("User", back_populates="recruiter_profile")

    def __repr__(self) -> str:
        return f"<RecruiterProfile id={self.id} user_id={self.user_id} name={self.first_name!r} {self.last_name!r}>"
