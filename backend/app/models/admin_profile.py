"""
app/models/admin_profile.py
===========================
MVC ROLE: **MODEL** (backend). ORM for `admin_profiles` — the editable profile of
an admin account (admins have no candidate/recruiter profile and `users` carries
no name). One-to-one with `users`. See
docs/sprints/sprint-17-advanced-admin-control-center/SPRINT_ARCHITECTURE.md §1.1.
"""

import uuid
from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, Integer, String, Uuid, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base


class AdminProfile(Base):
    __tablename__ = "admin_profiles"

    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=uuid.uuid4)

    # One-to-one with the owning admin account. UNIQUE + CASCADE + indexed.
    user_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("users.id", ondelete="CASCADE"),
        unique=True,
        nullable=False,
        index=True,
    )

    full_name: Mapped[str | None] = mapped_column(String(150), nullable=True)
    # Relative path under /files/avatars/… (uploaded avatar). Empty -> fallback.
    avatar_path: Mapped[str | None] = mapped_column(String(300), nullable=True)
    # male / female / other — drives the fallback admin avatar.
    gender: Mapped[str | None] = mapped_column(String(20), nullable=True)
    phone: Mapped[str | None] = mapped_column(String(40), nullable=True)

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False
    )

    user = relationship("User", back_populates="admin_profile")

    def __repr__(self) -> str:
        return f"<AdminProfile id={self.id} user_id={self.user_id} name={self.full_name!r}>"
