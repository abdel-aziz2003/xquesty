# Sprint 8 — Report (CV Upload & Parsing)

> **Outcome:** Candidates upload CVs; files are stored and served, and basic
> skills/experience are extracted by a placeholder parser. **14/14 API tests pass;
> frontend builds clean.**

## 1. What shipped
| Capability | How |
|------------|-----|
| Upload CV | `POST /cvs/upload` (multipart, validated) → file saved + parsed |
| List CVs | `GET /cvs/me` (with parsed skills/experience) |
| Delete CV | `DELETE /cvs/{id}` (owner; removes the file too) |
| Download | files served read-only at `/files/cvs/...` |

## 2. Database & storage
`cvs` table (migration `4abf7c465094`); files under `backend/uploads/cvs/`, mounted
at `/files`.
![cvs table](screenshots/01-cvs-table.png)

## 3. Backend
`models/cv.py`, `schemas/cv.py`, `services/cv_parser.py` (placeholder),
`services/cv_service.py`, `routers/cv.py`; `main.py` mounts StaticFiles.
![CV API](screenshots/02-cv-api.png)

## 4. Frontend
`CVUpload.jsx`, `CVPreviewCard.jsx`, `CVParsedInfoSection.jsx`, `cvApi.js`.
![Stitch — CV desktop](screenshots/09-stitch-cv-desktop.png)
![Stitch — CV mobile](screenshots/10-stitch-cv-mobile.png)

## 5. Testing
`backend/check_cvs_api.py` — **14/14 passed**: auth (401, candidate-only 403),
validation (bad extension 400, empty 400), upload (201) with `parsed_skills`
(Python/FastAPI/PostgreSQL/Docker/AWS/SQL detected) + `file_url`, list, delete
(204→gone). `npm run build` clean.

## 6. MVC flow
![MVC flow](screenshots/08-cv-mvc-flow.png)

## 7. Problems & fixes
- **Transient Supabase DNS.** The pooler host intermittently failed to resolve
  ("Temporary failure in name resolution"); `pool_pre_ping` reconnects — retrying
  the request/script succeeds. Not a code issue.
- **Stale dev server.** As in Sprint 7, restart uvicorn (no-reload) before testing
  so the new router loads.

## 8. Verification checklist
- [x] `cvs` table + migration; `/files` static serving
- [x] upload (multipart, type/size validated) + list + delete (owner)
- [x] placeholder parser fills skills/experience deterministically
- [x] CV/Documents page + components wired into candidate portal
- [x] 14/14 API tests; frontend build clean
- [x] docs + Stitch + MVC + screenshots + PDF

## 9. Notes / deferred
- Real PDF/DOCX text extraction + AI parsing is **Sprint 9**; the same `cvs`
  columns (`extracted_text`, `parsed_skills`, `parsed_experience`) will be filled
  by the real engine.
