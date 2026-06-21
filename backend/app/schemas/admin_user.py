"""
app/schemas/admin_user.py
=========================
MVC ROLE: **MODEL** (backend). Schemas for admin management of NON-admin users
(candidates/recruiters) and of ADMIN users. Admins never appear in the user list.
"""

from datetime import datetime
from typing import Literal

from pydantic import BaseModel, EmailStr, Field


# ---- Non-admin users (candidates/recruiters) ----
class UserAdminOut(BaseModel):
    id: int
    email: str
    role: str
    is_active: bool
    full_name: str | None = None
    headline: str | None = None
    avatar_url: str | None = None
    gender: str | None = None
    created_at: datetime


class UserAdminCreate(BaseModel):
    email: EmailStr
    password: str = Field(min_length=8, max_length=72)
    role: Literal["candidate", "recruiter"]
    first_name: str | None = None
    last_name: str | None = None


class UserAdminUpdate(BaseModel):
    email: EmailStr | None = None
    first_name: str | None = None
    last_name: str | None = None
    headline: str | None = None
    is_active: bool | None = None


class PasswordReset(BaseModel):
    new_password: str = Field(min_length=8, max_length=72)


class StatusUpdate(BaseModel):
    is_active: bool
    reason: str | None = None


# ---- Admin users ----
class AdminUserOut(BaseModel):
    id: int
    email: str
    full_name: str | None = None
    is_active: bool
    is_self: bool = False
    created_at: datetime


class AdminUserCreate(BaseModel):
    email: EmailStr
    password: str = Field(min_length=8, max_length=72)
    full_name: str | None = None


class AdminUserUpdate(BaseModel):
    email: EmailStr | None = None
    full_name: str | None = None
