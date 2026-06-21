"""
app/services/api_key_service.py
===============================
MVC ROLE: **CONTROLLER** (backend). API-key CRUD with encryption + masking.
The plaintext key is encrypted (Fernet) before storage and NEVER returned to the
frontend. `get_active_key(provider)` decrypts server-side for internal AI use.
"""

import uuid

from fastapi import HTTPException
from sqlalchemy.orm import Session

from app.core import crypto
from app.models.api_key import ApiKey


def list_keys(db: Session) -> list[ApiKey]:
    return db.query(ApiKey).order_by(ApiKey.created_at.desc()).all()


def upsert_key(db: Session, provider: str, raw_key: str) -> ApiKey:
    """Create or replace the key for a provider. Stores it encrypted + masked."""
    if not crypto.crypto_available():
        raise HTTPException(
            status_code=503,
            detail="Encryption unavailable on the server; key not stored. Install 'cryptography'.",
        )
    provider = (provider or "openai").strip().lower()
    raw_key = raw_key.strip()
    encrypted = crypto.encrypt(raw_key)
    masked = crypto.mask(raw_key)

    existing = db.query(ApiKey).filter(ApiKey.provider == provider).first()
    if existing:
        existing.encrypted_key = encrypted
        existing.masked_key = masked
        existing.is_active = True
        db.commit()
        db.refresh(existing)
        return existing
    row = ApiKey(provider=provider, encrypted_key=encrypted, masked_key=masked, is_active=True)
    db.add(row)
    db.commit()
    db.refresh(row)
    return row


def update_key(db: Session, key_id: uuid.UUID, raw_key: str | None, is_active: bool | None) -> ApiKey:
    row = db.query(ApiKey).filter(ApiKey.id == key_id).first()
    if row is None:
        raise HTTPException(status_code=404, detail="API key not found")
    if raw_key is not None:
        if not crypto.crypto_available():
            raise HTTPException(status_code=503, detail="Encryption unavailable; key not updated.")
        raw_key = raw_key.strip()
        row.encrypted_key = crypto.encrypt(raw_key)
        row.masked_key = crypto.mask(raw_key)
    if is_active is not None:
        row.is_active = is_active
    db.commit()
    db.refresh(row)
    return row


def delete_key(db: Session, key_id: uuid.UUID) -> None:
    row = db.query(ApiKey).filter(ApiKey.id == key_id).first()
    if row is None:
        raise HTTPException(status_code=404, detail="API key not found")
    db.delete(row)
    db.commit()


def get_active_key(db: Session, provider: str = "openai") -> str | None:
    """Decrypt the active key for internal AI use (never exposed to clients)."""
    row = (
        db.query(ApiKey)
        .filter(ApiKey.provider == provider.lower(), ApiKey.is_active.is_(True))
        .first()
    )
    if row is None:
        return None
    return crypto.decrypt(row.encrypted_key)
