# Sprint 2 — Authentication (index)

Sprint 2 adds real authentication: a `users` table on **Supabase PostgreSQL**,
custom JWT login/refresh, and a React auth UI (landing → register/login →
protected dashboard → logout).

> **Database source of truth:** the application uses **Supabase PostgreSQL**
> (`DATABASE_URL` :6543 for the app, `DIRECT_URL` :5432 for Alembic). **SQLite is
> not the application database** — it is only an option for isolated unit tests.
> See [`../../architecture/DATABASE_ARCHITECTURE.md`](../../architecture/DATABASE_ARCHITECTURE.md).

## Documents
- [`SPRINT_ARCHITECTURE.md`](SPRINT_ARCHITECTURE.md) — design of the auth system
- [`SPRINT_FOLDER_STRUCTURE.md`](SPRINT_FOLDER_STRUCTURE.md) — files added/changed
- [`SPRINT_IMPLEMENTATION_PLAN.md`](SPRINT_IMPLEMENTATION_PLAN.md) — the build steps
- [`MVC_MAPPING.md`](MVC_MAPPING.md) — **Model–View–Controller breakdown** of the
  authentication feature: every file classified as Model, View, or Controller,
  with the reason, purpose, key code, and the end-to-end MVC flow
- [`SPRINT_REPORT.md`](SPRINT_REPORT.md) — **final report**: corrected DB explanation,
  landing-button fix, backend/frontend files, auth flow, screenshots, testing,
  problems & fixes, verification checklist
- [`sprint-02-authentication.pdf`](sprint-02-authentication.pdf) — the compiled PDF
  (built with `docs/tools/build_pdf.py 2`), now including the MVC chapter

## Rebuild
```
# from project root, with backend venv + frontend dev server running:
backend\.venv\Scripts\python.exe docs\tools\capture_screenshots_sprint02.py   # test + screenshots
backend\.venv\Scripts\python.exe docs\tools\build_pdf.py 2                     # -> sprint-02-authentication.pdf
```
