# Sprint 7 — Implementation Plan (Applications)

## Phase A — Database
1. `models/application.py` — Application (candidate_id FK→users, job_offer_id
   FK→job_offers, status default applied, cover_letter; UNIQUE candidate+job;
   read-only `job`/`candidate` relationships for nesting).
2. Register in `models/__init__.py`; migration `af4003d631e7` → upgrade head.

## Phase B — Backend MVC
3. `schemas/application.py` — Create (job_offer_id, cover_letter), StatusUpdate
   (validated), Out (nested JobOfferOut + candidate_email).
4. `services/application_service.py` — apply (404/409), list_for_candidate,
   withdraw (ownership), list_for_job (recruiter owns job), update_status.
5. `routers/application.py` — candidate + recruiter endpoints; mount in main.

## Phase C — Frontend MVC
6. `services/applicationApi.js`; `utils/applicationFormat.js`;
   `components/dashboard/candidateChrome.js`.
7. `pages/CandidateApplications.jsx`, `ApplyJob.jsx`, `RecruiterApplications.jsx`.
8. Routes in `App.jsx`; JobOfferDetails "View Applicants"; CandidateDashboard
   "My Applications" → /applications/me.

## Phase D — Testing
9. `backend/check_applications_api.py` — **20/20 passed** (auth, apply, duplicate
   409, unknown job 404, candidate list, recruiter applicants + email, ownership
   403, status update + 422, withdraw 204). `npm run build` clean.

## Phase E — Docs, screenshots, PDF
10. Stitch designs (candidate apps desktop/mobile, recruiter applicants desktop).
11. `capture_code_screenshots.py`, `capture_db_tables.py`, `build_pdf.py 7`.

## Screenshots
01 table · 02 API · 08 flow · 09–11 Stitch · 13–20 MVC code.

## Upgrade — steps completed (Applications)

1. `list_applicants_for_job` joins candidate profile + latest CV + match score.
2. `ApplicantOut` schema + `GET /jobs/{id}/applications` route.
3. `get_candidate_for_recruiter` with the "applied-to-your-job" 403 gate.
4. Frontend `ApplicantsList` + `ApplicantMatchCard` (sort by match, filter by
   status, status dropdown, CV link, view profile) embedded in job details.
5. `RecruiterCandidateDetailsPage` for the full candidate view.
6. Tests: `check_upgrade_api.py` covers applicants + matching + candidate details +
   cross-recruiter isolation — green.
