"""
app/models/api_key.py
=====================
MVC ROLE: **MODEL** (backend). ORM for `api_keys` — provider API keys (e.g.
OpenAI) used by the AI features. The secret is stored **encrypted** (Fernet) and
is **never returned** to the frontend; only `masked_key` is shown. See
docs/sprints/sprint-17-advanced-admin-control-center/SPRINT_ARCHITECTURE.md §1.2 / §5.2.
"""

import uuid
from datetime import datetime

from sqlalchemy import Boolean, DateTime, String, Text, Uuid, func
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base


class ApiKey(Base):
    __tablename__ = "api_keys"

    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=uuid.uuid4)

    # e.g. "openai" — unique per provider (one active key per provider).
    provider: Mapped[str] = mapped_column(String(40), nullable=False, unique=True, index=True)
    # Fernet-encrypted secret (ciphertext). Never exposed via the API.
    encrypted_key: Mapped[str] = mapped_column(Text, nullable=False)
    # Display-only masked form, e.g. "sk-****abcd".
    masked_key: Mapped[str] = mapped_column(String(40), nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False
    )

    def __repr__(self) -> str:
        return f"<ApiKey id={self.id} provider={self.provider!r} active={self.is_active}>"
