# Sprint 11 — Implementation Plan (Recruiter Dashboard live stats)

## Phase A — Backend (no migration)
1. `schemas/dashboard.py` — RecruiterDashboardOut (+ pipeline/recent item schemas).
2. `services/dashboard_service.py` — `recruiter_stats()` aggregating JobOffer +
   Application (+ CompanyProfile) for the recruiter.
3. `routers/dashboard.py` — `GET /dashboard/recruiter`; mount in main.

## Phase B — Frontend
4. `services/dashboardApi.js` — getRecruiterDashboard / getCandidateDashboard.
5. `pages/RecruiterDashboard.jsx` — fetch on mount; feed stat cards, pipeline
   columns (counts + recent applicants by status), completion card, recent list;
   graceful zero-fallback.

## Phase C — Testing
6. `backend/check_dashboard_recruiter_api.py` — **17/17 passed** (auth 401/403,
   empty zeros, live counts after company+job+application, pipeline Applied,
   recent role/applicant). `npm run build` clean.

## Phase D — Docs, screenshots, PDF
7. Reuse the approved recruiter dashboard Stitch design (copied as 09/10);
   `capture_code_screenshots.py`; `build_pdf.py 11`.

## Screenshots
02 API · 08 flow · 09–10 Stitch (reused recruiter dashboard) · 13–17 MVC code.

## Upgrade — steps completed (Recruiter Dashboard)

1. Added `profile_picture_url` + `gender` to the recruiter model + migration.
2. Mirrored the candidate settings service: `/recruiter/me` (GET/PUT upsert),
   avatar upload, email + password change (reusing `candidate_service` avatar
   storage + magic-byte validation).
3. Built `RecruiterProfileDropdown` and moved Profile/Settings/Logout into it;
   refocused the sidebar via `recruiterChrome`.
4. Built `RecruiterSettingsPage` + three tab components + `AvatarUpload`.
5. Wired the dropdown into every recruiter page; added routes
   `/recruiter/settings` and `/recruiter/candidates/:id`.
6. Tests: `check_upgrade_api.py` (me, avatar, email, password, candidate details)
   + original `check_recruiter_api.py` (16/16) — green.
