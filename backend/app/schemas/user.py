"""
app/schemas/user.py
===================
MVC ROLE: **MODEL** (backend). Pydantic schemas are data-shape definitions —
they describe and validate the structure of data crossing the API boundary.
They are part of the Model layer (data structures), kept deliberately separate
from the SQLAlchemy table model so the API shape can differ from the DB shape.

Pydantic shapes for user data crossing the API boundary.

  * UserCreate — what the client SENDS to register (includes the raw password).
  * UserOut    — what the API RETURNS (no password/hash, ever).

Keeping these separate from the SQLAlchemy model is what stops the password
hash from leaking out in responses.
"""

from datetime import datetime

from pydantic import BaseModel, ConfigDict, EmailStr, Field, field_validator

from app.models.user import UserRole


class UserCreate(BaseModel):
    """Registration payload."""
    email: EmailStr
    password: str = Field(min_length=8, max_length=72)
    role: UserRole = UserRole.CANDIDATE

    @field_validator("role")
    @classmethod
    def reject_admin(cls, value: UserRole) -> UserRole:
        # Admins are seeded manually — you cannot self-register as one.
        if value == UserRole.ADMIN:
            raise ValueError("Cannot register as admin")
        return value


class UserOut(BaseModel):
    """Safe public representation of a user."""
    model_config = ConfigDict(from_attributes=True)  # allow building from an ORM object

    id: int
    email: EmailStr
    role: UserRole
    is_active: bool
    created_at: datetime
