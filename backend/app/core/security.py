"""
app/core/security.py
====================
MVC ROLE: **CONTROLLER** (backend, logic helpers). Cryptographic logic used by
the auth Controllers/services: password hashing/verification and JWT
creation/decoding. It is application logic (the "how"), not stored data, so it
belongs to the Controller side rather than the Model.

All cryptography in one place:
  * password hashing/verification with bcrypt (used directly)
  * JWT creation/decoding for access & refresh tokens (python-jose)

Routers and services call these helpers; they never touch bcrypt or jose
directly.
"""

from datetime import datetime, timedelta, timezone
from typing import Any

import bcrypt
from jose import jwt

from app.core.config import settings


# ----------------------------------------------------------------------
# Passwords
# ----------------------------------------------------------------------
def hash_password(password: str) -> str:
    """Return a bcrypt hash of the password (safe to store)."""
    # bcrypt works on bytes and only considers the first 72 bytes.
    pwd_bytes = password.encode("utf-8")[:72]
    return bcrypt.hashpw(pwd_bytes, bcrypt.gensalt()).decode("utf-8")


def verify_password(password: str, password_hash: str) -> bool:
    """Check a plaintext password against a stored bcrypt hash."""
    pwd_bytes = password.encode("utf-8")[:72]
    try:
        return bcrypt.checkpw(pwd_bytes, password_hash.encode("utf-8"))
    except ValueError:
        return False


# ----------------------------------------------------------------------
# JWT
# ----------------------------------------------------------------------
def _create_token(subject: Any, role: str, token_type: str, expires_delta: timedelta) -> str:
    """Build a signed JWT with standard claims."""
    now = datetime.now(timezone.utc)
    payload = {
        "sub": str(subject),     # subject = user id (as a string, per JWT spec)
        "role": role,            # convenience claim for quick role checks
        "type": token_type,      # "access" or "refresh" — keeps them distinct
        "iat": now,              # issued-at
        "exp": now + expires_delta,  # expiry
    }
    return jwt.encode(payload, settings.SECRET_KEY, algorithm=settings.ALGORITHM)


def create_access_token(subject: Any, role: str) -> str:
    """Short-lived token sent on every request."""
    return _create_token(
        subject, role, "access",
        timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES),
    )


def create_refresh_token(subject: Any, role: str) -> str:
    """Long-lived token used only to obtain new access tokens."""
    return _create_token(
        subject, role, "refresh",
        timedelta(days=settings.REFRESH_TOKEN_EXPIRE_DAYS),
    )


def decode_token(token: str) -> dict[str, Any]:
    """Decode & verify a JWT. Raises jose.JWTError if invalid/expired."""
    return jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])
