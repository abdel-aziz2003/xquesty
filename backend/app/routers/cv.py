"""
app/routers/cv.py
=================
MVC ROLE: **CONTROLLER** (backend). FastAPI router for candidate CVs.
  POST   /cvs/upload   multipart upload (candidate)
  GET    /cvs/me       the candidate's CVs (candidate)
  DELETE /cvs/{id}     delete own CV (candidate)
"""

import uuid

from fastapi import APIRouter, Depends, File, UploadFile, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.deps import require_role
from app.models.user import User
from app.schemas.cv import CVOut
from app.services import cv_service

router = APIRouter(prefix="/cvs", tags=["CVs"])
candidate_only = require_role("candidate")


@router.post("/upload", response_model=CVOut, status_code=status.HTTP_201_CREATED)
async def upload_cv(
    file: UploadFile = File(...),
    current_user: User = Depends(candidate_only),
    db: Session = Depends(get_db),
):
    """Upload a CV file; validates type/size and runs the placeholder parser."""
    content = await file.read()
    return cv_service.save_upload(db, current_user.id, file.filename, content)


@router.get("/me", response_model=list[CVOut])
def my_cvs(
    current_user: User = Depends(candidate_only),
    db: Session = Depends(get_db),
):
    """List the current candidate's uploaded CVs."""
    return cv_service.list_for_candidate(db, current_user.id)


@router.delete("/{cv_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_cv(
    cv_id: uuid.UUID,
    current_user: User = Depends(candidate_only),
    db: Session = Depends(get_db),
):
    """Delete the candidate's own CV."""
    cv_service.delete_cv(db, cv_id, current_user.id)
    return None
