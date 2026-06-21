# Sprint 6 — Implementation Plan (Job Offers)

## Phase A — Database
1. `models/job.py` — `JobOffer` (UUID id; `company_id` FK→company_profiles CASCADE;
   `recruiter_id` FK→users CASCADE; title NOT NULL; description; location;
   employment_type; experience_level; salary_min/max; required_skills JSON;
   status default draft; timestamps).
2. Register in `models/__init__.py`; add `jobs` back-ref on `CompanyProfile`.
3. `alembic revision --autogenerate` → review → `upgrade head` (rev `5fabeed41876`).

## Phase B — Backend MVC
4. `schemas/job.py` — Create/Update/Out + allow-list & range validators.
5. `services/job_service.py` — list_for_recruiter, get_by_id, create (400 if no
   company), update/delete (404/403 ownership).
6. `routers/job.py` — GET/POST/PUT/DELETE /jobs + GET /jobs/{id}; mount in main.

## Phase C — Frontend MVC
7. `services/jobApi.js`; `utils/jobFormat.js`; `components/dashboard/recruiterChrome.js`.
8. `pages/JobOffers.jsx` (list + filters), `JobOfferForm.jsx` (create/edit),
   `JobOfferDetails.jsx` (detail + delete).
9. Routes in `App.jsx`; repoint recruiter dashboard Job Postings/Post/Create.

## Phase D — Testing
10. `backend/check_jobs_api.py` — 21 checks (CRUD, validation, auth, ownership,
    no-company, unknown id). **Result: 21/21 passed.**
11. `npm run build` — clean.

## Phase E — Docs, screenshots, PDF
12. Stitch designs (list/detail/form desktop+mobile) downloaded.
13. `capture_code_screenshots.py` (code + flow + API), `capture_db_tables.py`
    (live table). `build_pdf.py 6`.

## Screenshots
| File | Shows |
|------|-------|
| 01-jobs-table.png | live `job_offers` structure |
| 02-jobs-api.png | API endpoints summary |
| 08-jobs-mvc-flow.png | MVC flow |
| 09–12 | Stitch list (desktop/mobile), detail, form |
| 13–20 | MVC code (model, schemas, migration, jobApi, list, form, router, service) |

## Upgrade — steps completed (Job Offers)

1. Added `is_active`/`archived_at` to the model + migration `b2d4f6a8c1e3`.
2. Auto-create the public link inside `create_job`.
3. Added disable/enable/archive service functions + routes (owner-only).
4. Added `_attach_meta` to surface `public_slug` + `applicants_count` on `JobOfferOut`.
5. Frontend: per-job actions on the list, link card + actions on details.
6. Tests: `backend/check_upgrade_api.py` (auto-link, disable/enable/archive,
   isolation) — green.
