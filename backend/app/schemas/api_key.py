"""
app/schemas/api_key.py
======================
MVC ROLE: **MODEL** (backend). API-key schemas. The full key is NEVER returned —
only the masked form. See Sprint 17 §5.2.
"""

import uuid
from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class ApiKeyOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    provider: str
    masked_key: str
    is_active: bool
    created_at: datetime
    updated_at: datetime


class ApiKeyCreate(BaseModel):
    provider: str = "openai"
    key: str = Field(min_length=8)


class ApiKeyUpdate(BaseModel):
    key: str | None = Field(default=None, min_length=8)
    is_active: bool | None = None
