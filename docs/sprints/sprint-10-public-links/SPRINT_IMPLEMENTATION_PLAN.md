# Sprint 10 — Implementation Plan (Public Job Links)

## Phase A — Database
1. `models/job_link.py` — JobOfferLink (unique job_offer_id, unique slug, is_active).
2. Extend `models/application.py` — candidate_id nullable + applicant_name/email/source.
3. Migration `372e84fba0bf` (hand-fix: `source` add uses `server_default='platform'`
   so existing rows stay valid) → upgrade head.

## Phase B — Backend MVC
4. `schemas/public.py` — JobLinkOut / PublicJobOut (sanitized) / PublicApplicationCreate
   (regex email validator, no extra deps).
5. `services/public_service.py` — create_or_get_link (ownership), get_public_job
   (active slug + non-closed), public_apply (Application source=public).
6. `routers/public.py` — link_router (recruiter) + public_router (no auth); mount both.
7. `services/application_service.py` — candidate_email falls back to applicant_email.

## Phase C — Frontend MVC
8. `services/publicApi.js`; `components/public/PublicApplicationForm.jsx`.
9. `pages/PublicJob.jsx` (no chrome); PUBLIC route in `App.jsx`; "Share link" on
   JobOfferDetails (copies the URL).

## Phase D — Testing
10. `backend/check_public_api.py` — **20/20 passed** (link create idempotent +
    403 for candidate; public GET no-auth + sanitized + 404; public apply 201 +
    bad email 422; public app visible to recruiter; **platform regression**).
    Re-ran `check_applications_api.py` → **20/20** (no regression). Build clean.

## Phase E — Docs, screenshots, PDF
11. Stitch public job desktop/mobile; `capture_code_screenshots.py`,
    `capture_db_tables.py`, `build_pdf.py 10`.

## Screenshots
01 table · 02 API · 08 flow · 09–10 Stitch · 13–20 MVC code.

## Upgrade — steps completed (Public Links)

1. `regenerated_at` column + `regenerate_link` service + route.
2. Availability checks (disabled/closed/archived -> 404) on view + apply.
3. Duplicate-by-email guard on anonymous apply (409).
4. `JobPublicLinkCard` (copy + regenerate) on job details.
5. `PublicApplicationFlow` role-aware section + Register/Login return-URL support.
6. Tests: `check_upgrade_api.py` (regenerate, old slug dies, dup apply, disabled
   hidden) + original `check_public_api.py` (20/20) — green.
