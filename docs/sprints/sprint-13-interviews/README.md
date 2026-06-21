# Sprint 13 — Interview Management (index)

Recruiters schedule and manage interviews for applications; candidates view their
own interviews. The candidate dashboard's "Interviews" stat is now live.

## Documents
- `SPRINT_ARCHITECTURE.md` · `SPRINT_FOLDER_STRUCTURE.md` · `SPRINT_IMPLEMENTATION_PLAN.md`
- `STITCH_DESIGN.md` (interviews list + schedule form) · `MVC_MAPPING.md` · `SPRINT_REPORT.md`
- `sprint-13-interviews.pdf`

## Fields (`interviews`)
`id` (UUID), `application_id` (FK→applications), `scheduled_at`, `mode`
(remote/onsite/phone), `location_or_link`, `status` (scheduled/completed/cancelled),
`notes`, `created_at`, `updated_at`.

## Endpoints
- `POST /interviews` (recruiter, owns the application's job)
- `GET /interviews/me` (role-aware: candidate's own / recruiter's across jobs)
- `GET /interviews/application/{application_id}` (owner candidate or owning recruiter)
- `PUT /interviews/{id}` (recruiter — reschedule / status / notes)

## Rebuild
```
backend\.venv\Scripts\python.exe docs\tools\capture_code_screenshots.py
backend\.venv\Scripts\python.exe docs\tools\capture_db_tables.py
backend\.venv\Scripts\python.exe docs\tools\build_pdf.py 13
```
