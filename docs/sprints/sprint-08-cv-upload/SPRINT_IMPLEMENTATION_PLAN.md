# Sprint 8 — Implementation Plan (CV Upload & Parsing)

## Phase A — Database & storage
1. `models/cv.py` — CV (candidate_id FK, file_url, original_filename,
   extracted_text, parsed_skills JSON, parsed_experience JSON, created_at).
2. Register in `models/__init__.py`; migration `4abf7c465094` → upgrade head.
3. `main.py` mounts `/files` (StaticFiles over `backend/uploads`).

## Phase B — Backend MVC
4. `services/cv_parser.py` — placeholder extract_text/parse_skills/parse_experience.
5. `services/cv_service.py` — save_upload (validate type/size, write file, parse,
   persist), list_for_candidate, delete_cv (ownership + remove file).
6. `schemas/cv.py` (CVOut); `routers/cv.py` (upload/list/delete); mount in main.

## Phase C — Frontend MVC
7. `services/cvApi.js`; `components/cv/CVPreviewCard.jsx`, `CVParsedInfoSection.jsx`.
8. `pages/CVUpload.jsx` (dropzone + list + parsed panel); route `/cv`; candidate
   nav + dashboard "Upload CV".

## Phase D — Testing
9. `backend/check_cvs_api.py` — **14/14 passed** (auth 401/403, bad type 400, empty
   400, upload 201 + parsed skills + file_url, list, delete 204→gone). Build clean.

## Phase E — Docs, screenshots, PDF
10. Stitch CV desktop/mobile; `capture_code_screenshots.py`, `capture_db_tables.py`,
    `build_pdf.py 8`.

## Screenshots
01 table · 02 API · 08 flow · 09–10 Stitch · 13–20 MVC code (model, schemas,
migration, parser, cvApi, page, router, service).
