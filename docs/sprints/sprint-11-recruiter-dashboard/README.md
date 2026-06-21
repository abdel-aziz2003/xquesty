# Sprint 11 — Recruiter Dashboard (live stats) (index)

Wires the (already Stitch-designed) recruiter dashboard to **live data** via a new
`GET /dashboard/recruiter` stats endpoint that aggregates jobs, applications,
pipeline and recent applicants.

> The recruiter dashboard UI was designed & approved in the dashboards-redesign
> work; this sprint adds the backend stats endpoint and replaces the placeholder
> numbers with real aggregates. No new table.

## Documents
- `SPRINT_ARCHITECTURE.md` · `SPRINT_FOLDER_STRUCTURE.md` · `SPRINT_IMPLEMENTATION_PLAN.md`
- `STITCH_DESIGN.md` (reuses the approved recruiter dashboard design) · `MVC_MAPPING.md` · `SPRINT_REPORT.md`
- `sprint-11-recruiter-dashboard.pdf`

## Endpoint
`GET /dashboard/recruiter` (recruiter) → `active_jobs, total_jobs,
total_applicants, new_applications, shortlisted, positions_filled, has_company,
pipeline[stage,count], recent_applications[...]`.

## Rebuild
```
backend\.venv\Scripts\python.exe docs\tools\capture_code_screenshots.py
backend\.venv\Scripts\python.exe docs\tools\build_pdf.py 11
```

## Upgrade — Profile dropdown, settings & avatar

The recruiter sidebar now focuses on work; Profile/Settings/Logout live in a
top-right avatar dropdown. A new settings page edits the profile (with drag-and-drop
avatar upload), email and password.
