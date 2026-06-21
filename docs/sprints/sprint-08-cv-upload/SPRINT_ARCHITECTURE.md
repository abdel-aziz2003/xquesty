# Sprint 8 — Architecture (CV Upload & Parsing)

> **Goal:** Candidates upload CVs; the system stores the file and extracts basic
> info (skills, experience). Adds the `cvs` table, multipart upload + static file
> serving, a placeholder parsing service, and a CV/Documents page.

**Out of scope:** real PDF/DOCX text extraction and AI parsing (Sprint 9). Today
`.txt` is read directly; other formats store a labelled placeholder.

## 1. Database — `cvs`
| Column | Type | Notes |
|--------|------|-------|
| `id` | UUID | PK |
| `candidate_id` | Integer | FK→users.id, CASCADE, indexed |
| `file_url` | String(500) | `/files/cvs/<uuid>.<ext>` |
| `original_filename` | String(255) | as uploaded |
| `extracted_text` | Text | placeholder/real text |
| `parsed_skills` | JSON | list of skills |
| `parsed_experience` | JSON | list of `{role, company}` |
| `created_at` | DateTime(tz) | audit |

A candidate may upload multiple CVs (no unique constraint). Migration `4abf7c465094`.

![cvs table](screenshots/01-cvs-table.png)

## 2. File storage & serving
Uploaded bytes are written to `backend/uploads/cvs/<uuid><ext>` and served
read-only via `app.mount("/files", StaticFiles(...))`. `file_url` stores the
public path; the frontend resolves it against the API base for download.

## 3. Backend layered design
```
routers/cv.py (multipart UploadFile) -> services/cv_service.py (validate/save)
   -> services/cv_parser.py (extract_text / parse_skills / parse_experience)
   -> models/cv.py (CV ORM) ; shaped by schemas/cv.py (CVOut)
   guarded by core/deps.py require_role("candidate")
```

## 4. API endpoints
![CV API](screenshots/02-cv-api.png)

| Method | Path | Role | Returns |
|--------|------|------|---------|
| POST | `/cvs/upload` | candidate | `201 CVOut` · `400` bad type/size · `403`/`401` |
| GET | `/cvs/me` | candidate | `200 [CVOut]` |
| DELETE | `/cvs/{id}` | candidate | `204` · `403`/`404` |

## 5. Parsing (placeholder — Sprint 9 replaces it)
`cv_parser.extract_text` decodes `.txt`; for PDF/DOCX returns a labelled
placeholder. `parse_skills` keyword-scans a small vocabulary; `parse_experience`
applies a "Role at Company" regex. Deterministic and dependency-free.

## 6. Frontend
```
/cv   CVUpload  (dropzone + Your CVs list + Parsed information)
components/cv/CVPreviewCard.jsx   one CV row (download + delete)
components/cv/CVParsedInfoSection.jsx   skills + experience panel
services/cvApi.js   uploadCV (FormData) / listMyCVs / deleteCV / fileUrl
```
Candidate shell (`candidateChrome`, CV/Documents active). The candidate dashboard
"Upload CV" quick action routes to `/cv`.

## 7. Validation & security
Type must be PDF/DOCX/DOC/TXT; size ≤5MB; non-empty (400 otherwise). Upload/list/
delete require the **candidate** role; delete is owner-only. Files are served
read-only.

## 8. Exit criteria
- [x] `cvs` table + migration; file storage + `/files` serving
- [x] upload (multipart) + list + delete with validation + ownership
- [x] placeholder parser fills skills/experience
- [x] CV/Documents page wired into the candidate portal
- [x] 14/14 API tests; frontend builds clean
- [x] docs + Stitch + MVC + screenshots + PDF
