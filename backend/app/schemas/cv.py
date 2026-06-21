"""
app/schemas/cv.py
=================
MVC ROLE: **MODEL** (backend). Pydantic response schema for a CV. There is no
Create schema — upload is multipart/form-data handled in the router.
"""

import uuid
from datetime import datetime

from pydantic import BaseModel, ConfigDict


class CVOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    candidate_id: int
    file_url: str
    original_filename: str
    extracted_text: str | None
    parsed_skills: list[str] | None
    parsed_experience: list[dict] | None
    created_at: datetime
