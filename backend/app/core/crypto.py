"""
app/core/crypto.py
==================
MVC ROLE: **CONTROLLER** helper (backend, security). Symmetric encryption for
secrets at rest (API keys). Uses Fernet with a key derived from `SECRET_KEY`, so
no extra secret needs managing. The full secret is only ever decrypted
server-side for internal AI calls — never returned to clients.

Security note (Sprint 17 §5.2): if `cryptography` is unavailable, encryption is
disabled and `encrypt()` raises — callers refuse to store plaintext, and AI
features stay disabled rather than persisting an unencrypted key.
"""

import base64
import hashlib

from app.core.config import settings

try:
    from cryptography.fernet import Fernet, InvalidToken
    _CRYPTO_AVAILABLE = True
except Exception:  # pragma: no cover - environment without cryptography
    Fernet = None  # type: ignore
    InvalidToken = Exception  # type: ignore
    _CRYPTO_AVAILABLE = False


def crypto_available() -> bool:
    return _CRYPTO_AVAILABLE


def _fernet() -> "Fernet":
    if not _CRYPTO_AVAILABLE:
        raise RuntimeError("cryptography is not installed; cannot encrypt secrets")
    # Derive a stable 32-byte urlsafe-base64 key from SECRET_KEY.
    digest = hashlib.sha256(settings.SECRET_KEY.encode("utf-8")).digest()
    return Fernet(base64.urlsafe_b64encode(digest))


def encrypt(plaintext: str) -> str:
    """Encrypt a secret. Raises RuntimeError if crypto is unavailable."""
    return _fernet().encrypt(plaintext.encode("utf-8")).decode("utf-8")


def decrypt(ciphertext: str) -> str | None:
    """Decrypt a stored secret, or None if it cannot be decrypted."""
    if not _CRYPTO_AVAILABLE:
        return None
    try:
        return _fernet().decrypt(ciphertext.encode("utf-8")).decode("utf-8")
    except InvalidToken:
        return None


def mask(secret: str) -> str:
    """Return a display-safe masked form, e.g. 'sk-****abcd'."""
    secret = (secret or "").strip()
    if len(secret) <= 8:
        return "****"
    prefix = secret[:3] if secret.startswith("sk-") else secret[:2]
    return f"{prefix}****{secret[-4:]}"
