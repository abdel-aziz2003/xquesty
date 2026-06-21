# Sprint 8 — CV Upload & Parsing (index)

Candidates **upload a CV**; the system stores the file and extracts basic
information (skills + experience). Parsing is a **placeholder** (keyword scan +
heuristic) — real AI arrives in Sprint 9.

## Documents
- `SPRINT_ARCHITECTURE.md` · `SPRINT_FOLDER_STRUCTURE.md` · `SPRINT_IMPLEMENTATION_PLAN.md`
- `STITCH_DESIGN.md` (CV/Documents desktop + mobile) · `MVC_MAPPING.md` · `SPRINT_REPORT.md`
- `sprint-08-cv-upload.pdf`

## Fields (`cvs`)
`id` (UUID), `candidate_id` (FK→users), `file_url`, `original_filename`,
`extracted_text`, `parsed_skills` (JSON), `parsed_experience` (JSON), `created_at`.

## Endpoints
`POST /cvs/upload` (multipart), `GET /cvs/me`, `DELETE /cvs/{id}` — all candidate-only.
Uploaded files are served read-only at `/files/cvs/...`.

## Rules
Allowed types: PDF/DOCX/DOC/TXT, ≤5MB. Files stored under `backend/uploads/cvs/`.
Delete is owner-only. Parsing: `.txt` is read directly; other formats get a
labelled placeholder; skills are keyword-scanned; experience uses a light
"Role at Company" heuristic.

## Rebuild
```
backend\.venv\Scripts\python.exe docs\tools\capture_code_screenshots.py
backend\.venv\Scripts\python.exe docs\tools\capture_db_tables.py
backend\.venv\Scripts\python.exe docs\tools\build_pdf.py 8
```
