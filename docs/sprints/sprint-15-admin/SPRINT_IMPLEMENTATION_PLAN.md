# Sprint 15 — Implementation Plan (Admin Panel)

## Phase A — Backend (no migration)
1. `schemas/admin.py` — AdminStatsOut / UserAdminOut / CompanyAdminOut / UserStatusUpdate.
2. `services/admin_service.py` — stats, list_users(role), set_user_status
   (cannot disable self), list_jobs, list_companies.
3. `routers/admin.py` — `/admin/*` endpoints under `require_role("admin")`; mount.
4. `seed_admin.py` — idempotent admin creation (self-registration stays blocked).

## Phase B — Frontend
5. `services/adminApi.js`; `components/dashboard/adminChrome.js`.
6. `pages/AdminDashboard.jsx`, `AdminUsers.jsx`, `AdminJobs.jsx`,
   `AdminCompanies.jsx`; routes; dispatcher routes admins to AdminDashboard.

## Phase C — Testing
7. Seed admin, then `backend/check_admin_api.py` — **17/17 passed**: self-register
   blocked (422), auth (401, recruiter/candidate 403), stats, users + role filter,
   enable/disable + cannot-disable-self (400), jobs + companies lists. Build clean.

## Phase D — Docs, screenshots, PDF
8. Stitch admin dashboard (desktop/mobile) + users; `capture_code_screenshots.py`;
   `build_pdf.py 15`.

## Screenshots
02 API · 08 flow · 09–11 Stitch (admin dashboard desktop/mobile, users) · 13–20 MVC code.
