# Sprint 6 — Job Offers (index)

Sprint 6 lets a **recruiter create and manage job offers**. Each job belongs to
the recruiter's **company** (Sprint 5) and is the entity candidates will apply to
(Sprint 7) and be matched against (Sprint 9).

By the end of Sprint 6 a recruiter can **create, list, view, edit, publish and
delete** job offers; any authenticated user can **read** a job by id.

## Documents
- [`SPRINT_ARCHITECTURE.md`](SPRINT_ARCHITECTURE.md) — design, DB, API, frontend, decisions
- [`SPRINT_FOLDER_STRUCTURE.md`](SPRINT_FOLDER_STRUCTURE.md) — files added/changed
- [`SPRINT_IMPLEMENTATION_PLAN.md`](SPRINT_IMPLEMENTATION_PLAN.md) — ordered build
- [`STITCH_DESIGN.md`](STITCH_DESIGN.md) — Stitch design chapter (list/detail/form, desktop+mobile)
- [`MVC_MAPPING.md`](MVC_MAPPING.md) — Model/View/Controller breakdown
- [`SPRINT_REPORT.md`](SPRINT_REPORT.md) — final report, tests, verification
- `sprint-06-job-offers.pdf` — compiled course-style PDF

## Fields (`job_offers`)
`id` (UUID), `company_id` (FK → company_profiles.id), `recruiter_id` (FK →
users.id), `title`, `description`, `location`, `employment_type`,
`experience_level`, `salary_min`, `salary_max`, `required_skills` (JSON list),
`status` (draft/open/closed), `created_at`, `updated_at`.

## Endpoints
- `GET /jobs` — recruiter's own jobs (recruiter)
- `POST /jobs` — create under the recruiter's company (recruiter)
- `GET /jobs/{id}` — fetch one job (any authenticated user)
- `PUT /jobs/{id}` — update own job (recruiter)
- `DELETE /jobs/{id}` — delete own job (recruiter)

## Rules
A recruiter must have a **company** before posting (400 otherwise). Ownership is
from the token; editing/deleting another recruiter's job → 403. Unknown id → 404.

## Rebuild
```
backend\.venv\Scripts\python.exe docs\tools\capture_code_screenshots.py
backend\.venv\Scripts\python.exe docs\tools\capture_db_tables.py
backend\.venv\Scripts\python.exe docs\tools\build_pdf.py 6
```

## Upgrade — Job Offer management & sharing

Every job now auto-generates a shareable public link on creation, and recruiters
can copy/regenerate it, disable/enable a job, and archive it. The list and detail
pages show an applicant count and a manage-action row. See SPRINT_ARCHITECTURE.md.
