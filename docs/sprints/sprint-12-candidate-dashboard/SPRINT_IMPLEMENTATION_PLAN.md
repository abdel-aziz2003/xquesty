# Sprint 12 — Implementation Plan (Candidate Dashboard & Settings Upgrade)

## Phase 0 — Architecture & MVC (docs first)
Update SPRINT_ARCHITECTURE / FOLDER_STRUCTURE / this plan / MVC_MAPPING before code.

## Phase 1 — Stitch MCP design (before React)
Generate 4 new screens in project `10981221022030183173` (design system
`assets/12818573245432219414`): Candidate Dashboard with profile dropdown,
Candidate Settings (My Profile + drag-drop upload), Recommended Jobs with search,
Job Details. Download PNGs to `screenshots/`. See `STITCH_DESIGN.md`.

## Phase 2 — Backend (one migration)
1. `models/candidate.py` — add nullable `gender`.
2. Migration `a1c2e3f4d5b6` — `add_column` gender; `alembic upgrade head`.
3. `schemas/candidate.py` — add `gender`; new shapes `CandidateMeOut`,
   `CandidateMeUpdate`, `EmailChange`, `PasswordChange`, `CandidateJobOut`,
   `RecommendedJobsPage`.
4. `services/candidate_service.py` — `me_payload`, `upsert_me`, `save_avatar`
   (type/size/magic-byte validation), `change_email`, `change_password`,
   `list_recommended_jobs`, `get_job_for_candidate`, `fallback_avatar`.
5. `routers/candidate.py` — 7 candidate-only endpoints.

## Phase 3 — Frontend
6. `services/candidateApi.js` — new calls + `resolveAvatarUrl`.
7. `components/dashboard/candidateChrome.js` — trim sidebar, add routes.
8. `components/dashboard/DashboardLayout.jsx` — `profileMenu` prop; hide sidebar
   logout; `Avatar` image support.
9. `components/dashboard/CandidateProfileDropdown.jsx` — avatar dropdown.
10. `components/candidate/AvatarUpload.jsx` + the three settings tab components.
11. `pages/CandidateSettingsPage.jsx`, `CandidateRecommendedJobsPage.jsx`,
    `CandidateJobDetailsPage.jsx`.
12. Wire `App.jsx` routes; update `CandidateDashboard.jsx` + the other candidate
    pages to the new chrome + dropdown.

## Phase 4 — Testing
13. `backend/check_candidate_settings_api.py` — **42/42 passed** (me empty/populated,
    upsert, invalid gender 422, avatar valid/bad-type/fake/oversize, password
    wrong/same/success+relogin, email wrong-pw/duplicate/success, recommended
    search/skills filters + pagination + role guard, job details + 404 + 403).
14. `backend/check_candidate_api.py` — **19/19** (no regression).
15. `npm run build` + `npm run lint` — clean.

## Phase 5 — Docs, screenshots, PDF
16. Update the 7 sprint docs + global architecture docs; map Stitch PNGs to the
    required screenshot slots; `build_pdf.py 12`.

## Screenshots
01 dashboard dropdown · 02 settings page · 03 profile upload · 04 account email ·
05 security password · 06 recommended search · 07 job details · 08–09 mobile ·
10–13 Stitch designs · 14–15 MVC code (reused).
