"""
app/schemas/admin_profile.py
============================
MVC ROLE: **MODEL** (backend). Schemas for the admin's OWN profile + password.
"""

from pydantic import BaseModel, EmailStr, Field


class AdminProfileOut(BaseModel):
    user_id: int
    email: str
    full_name: str | None = None
    gender: str | None = None
    phone: str | None = None
    avatar_url: str | None = None


class AdminProfileUpdate(BaseModel):
    full_name: str | None = None
    email: EmailStr | None = None
    gender: str | None = None
    phone: str | None = None


class PasswordChange(BaseModel):
    current_password: str
    new_password: str = Field(min_length=8, max_length=72)
