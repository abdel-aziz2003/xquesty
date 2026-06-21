"""
app/services/cv_service.py
==========================
MVC ROLE: **CONTROLLER** (backend, business logic) for CVs: validate + save the
uploaded file to local storage, run the placeholder parser, persist a row; list
and delete with ownership checks.
"""

import uuid
from pathlib import Path

from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.models.cv import CV
from app.services import cv_parser

# Local storage under backend/uploads/cvs (served read-only at /files by main.py).
UPLOAD_ROOT = Path(__file__).resolve().parents[2] / "uploads"
CV_DIR = UPLOAD_ROOT / "cvs"
ALLOWED_EXT = {".pdf", ".docx", ".doc", ".txt"}
MAX_BYTES = 5 * 1024 * 1024  # 5 MB


def save_upload(db: Session, candidate_id: int, filename: str, content: bytes) -> CV:
    ext = Path(filename).suffix.lower()
    if ext not in ALLOWED_EXT:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Unsupported file type. Allowed: {sorted(ALLOWED_EXT)}",
        )
    if len(content) == 0:
        raise HTTPException(status_code=400, detail="Empty file.")
    if len(content) > MAX_BYTES:
        raise HTTPException(status_code=400, detail="File too large (max 5MB).")

    CV_DIR.mkdir(parents=True, exist_ok=True)
    cv_id = uuid.uuid4()
    stored = f"{cv_id}{ext}"
    (CV_DIR / stored).write_bytes(content)

    text = cv_parser.extract_text(content, filename)
    cv = CV(
        id=cv_id,
        candidate_id=candidate_id,
        file_url=f"/files/cvs/{stored}",
        original_filename=filename,
        extracted_text=text,
        parsed_skills=cv_parser.parse_skills(text),
        parsed_experience=cv_parser.parse_experience(text),
    )
    db.add(cv)
    db.commit()
    db.refresh(cv)
    return cv


def list_for_candidate(db: Session, candidate_id: int) -> list[CV]:
    return (
        db.query(CV)
        .filter(CV.candidate_id == candidate_id)
        .order_by(CV.created_at.desc())
        .all()
    )


def delete_cv(db: Session, cv_id: uuid.UUID, candidate_id: int) -> None:
    cv = db.query(CV).filter(CV.id == cv_id).first()
    if cv is None:
        raise HTTPException(status_code=404, detail="CV not found")
    if cv.candidate_id != candidate_id:
        raise HTTPException(status_code=403, detail="Not your CV")
    # Best-effort remove the stored file.
    try:
        stored = CV_DIR / Path(cv.file_url).name
        if stored.exists():
            stored.unlink()
    except Exception:
        pass
    db.delete(cv)
    db.commit()
