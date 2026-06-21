# Sprint 13 — Implementation Plan (Interview Management)

## Phase A — Database
1. `models/interview.py` — Interview (application_id FK, scheduled_at, mode,
   location_or_link, status, notes; application relationship).
2. Register in `models/__init__.py`; migration `ed6b422bec7e` → upgrade head.

## Phase B — Backend MVC
3. `schemas/interview.py` — Create/Update/Out (+ mode/status validators,
   candidate_label/job_title display fields).
4. `services/interview_service.py` — create (ownership), list_for_user (role-aware),
   list_for_application (access check), update (ownership).
5. `routers/interview.py` — endpoints; mount in main.
6. `services/dashboard_service.py` — candidate interviews count = scheduled.

## Phase C — Frontend MVC
7. `services/interviewApi.js`; `components/interview/InterviewCard.jsx`.
8. `pages/InterviewList.jsx` (role-aware), `pages/ScheduleInterview.jsx`; routes;
   recruiter Pipeline → /interviews; "Schedule" button on applicants page.

## Phase D — Testing
9. `backend/check_interviews_api.py` — **19/19 passed** (auth 401/403 incl.
   other-recruiter, bad mode 422, schedule 201 + labels, candidate + recruiter
   /me, per-application, update/complete + ownership 403, candidate dashboard
   interviews count live). `npm run build` clean.

## Phase E — Docs, screenshots, PDF
10. Stitch interviews list (desktop/mobile) + schedule form;
    `capture_code_screenshots.py`, `capture_db_tables.py`, `build_pdf.py 13`.

## Screenshots
01 table · 02 API · 08 flow · 09–11 Stitch · 13–20 MVC code.
