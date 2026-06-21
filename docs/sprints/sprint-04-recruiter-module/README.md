# Sprint 4 — Recruiter Module (index)

Sprint 4 lets a **recruiter create and manage a recruiter profile**. It is the
role-specific counterpart to the Sprint 3 Candidate Module: a `recruiter_profiles`
table (one-to-one with a `users` row), a CRUD API under `/recruiter/profile`, and
a React profile page reachable from the dashboard.

By the end of Sprint 4 a recruiter can **view**, **create**, **edit**, and
**save** their profile.

## Documents
- [`SPRINT_ARCHITECTURE.md`](SPRINT_ARCHITECTURE.md) — design: recruiter
  architecture, database, API, frontend, decisions
- [`SPRINT_FOLDER_STRUCTURE.md`](SPRINT_FOLDER_STRUCTURE.md) — every file added/changed
- [`SPRINT_IMPLEMENTATION_PLAN.md`](SPRINT_IMPLEMENTATION_PLAN.md) — the ordered build
- [`STITCH_DESIGN.md`](STITCH_DESIGN.md) — **Stitch MCP design chapter** for the
  professional **Recruiter Dashboard** (Stitch-first redesign of the placeholder
  dashboard): prompt, generated desktop/mobile designs, component hierarchy,
  responsive strategy, and how the React maps to the design
- [`MVC_MAPPING.md`](MVC_MAPPING.md) — **Model–View–Controller breakdown**: every
  file classified as Model, View, or Controller, with the reason, purpose, key
  code, and the end-to-end MVC flow
- [`SPRINT_REPORT.md`](SPRINT_REPORT.md) — **final report**: files, endpoints,
  validation, testing, problems & fixes, verification checklist
- [`sprint-04-recruiter-module.pdf`](sprint-04-recruiter-module.pdf) — the compiled
  course-style PDF (Architecture + MVC + Database chapters)

## Fields
`id` (UUID), `user_id` (FK → users.id, unique), `first_name`, `last_name`,
`phone`, `position`, `department`, `bio`, `created_at`, `updated_at`.

## Endpoints
- `GET /recruiter/profile` — the current recruiter's own profile (404 if none)
- `POST /recruiter/profile` — create (409 if one exists)
- `PUT /recruiter/profile` — partial update (404 if none)

## Rules
Only **recruiter** users can manage a recruiter profile; one profile per user;
POST → 409 if it exists; GET/PUT → 404 if it does not; PUT is a partial update.

## Rebuild
```
# from project root, with backend venv + frontend dev server running:
backend\.venv\Scripts\python.exe docs\tools\capture_code_screenshots.py        # MVC code shots
backend\.venv\Scripts\python.exe docs\tools\capture_screenshots_sprint04.py    # UI/API shots
backend\.venv\Scripts\python.exe docs\tools\build_pdf.py 4                      # -> sprint-04-recruiter-module.pdf
```
