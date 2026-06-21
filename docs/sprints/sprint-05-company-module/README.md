# Sprint 5 — Company Module (index)

Sprint 5 lets a **recruiter create and manage a company profile**. It builds on
the Sprint 4 Recruiter Module: a `company_profiles` table (one-to-one with the
recruiter's `users` row), a CRUD API under `/company/profile`, and a React
**Company Profile** page reachable from the recruiter dashboard.

> **Status: STEP 1 (architecture) + STEP 2 (Stitch design) — documentation &
> design first, no code yet.** Per the agreed workflow this sprint is *designed
> and documented before any code is written*, and the Stitch design is approved
> before implementation. The documents below are the plan.

By the end of Sprint 5 a recruiter can **view**, **create**, **edit**, **save**,
and **complete** their company profile — and that company becomes the entity that
**future job offers will belong to** (Sprint 6+).

## Why a company is separate from the recruiter profile
A recruiter (Sprint 4) is a *person*; a company is the *organisation* they hire
for. Jobs belong to a **company**, not to a person, so the company needs its own
table and identity. Sprint 5 introduces that entity and ties exactly one company
to its owning recruiter.

## Documents
- [`SPRINT_ARCHITECTURE.md`](SPRINT_ARCHITECTURE.md) — the design: company
  architecture, database, API, frontend, decisions
- [`SPRINT_FOLDER_STRUCTURE.md`](SPRINT_FOLDER_STRUCTURE.md) — every file this
  sprint adds/changes, backend and frontend
- [`SPRINT_IMPLEMENTATION_PLAN.md`](SPRINT_IMPLEMENTATION_PLAN.md) — the ordered,
  step-by-step build (STEP 3 … STEP 9)
- [`STITCH_DESIGN.md`](STITCH_DESIGN.md) — **Stitch MCP design chapter** for the
  Company Profile page: prompt, desktop/mobile designs, component tree, responsive
  strategy, and how the React will map to the design
- [`MVC_MAPPING.md`](MVC_MAPPING.md) — **Model–View–Controller breakdown**: every
  planned file classified as Model, View, or Controller, with reason, purpose,
  key code, and the end-to-end MVC flow
- `SPRINT_REPORT.md` — *(created after implementation)* the final report: files,
  endpoints, validation, testing, problems & fixes, verification
- `sprint-05-company-module.pdf` — *(generated at STEP 9)* the compiled
  course-style PDF (Architecture + Stitch + MVC + Database chapters)

## Fields (`company_profiles`)
`id` (UUID), `recruiter_id` (FK → users.id, **unique**), `company_name`,
`industry`, `website`, `location`, `company_size`, `description`, `logo_url`,
`linkedin_url`, `created_at`, `updated_at`.

## Endpoints
- `GET /company/profile` — the current recruiter's own company (404 if none)
- `POST /company/profile` — create (409 if one exists)
- `PUT /company/profile` — partial update (404 if none)
- `GET /company/profile/{id}` — fetch a company by id (any authenticated user)

## Rules
One **recruiter → one company** (unique `recruiter_id`); the owning recruiter must
exist and have the **recruiter** role; ownership is derived from the access token;
`GET /{id}` is readable by any authenticated user (so candidates can view a
company on a job posting in a later sprint).

## How this maps to the requested steps
| Step | What it covers | Where |
|------|----------------|-------|
| STEP 1 | Architecture | the five `.md` files here |
| STEP 2 | Stitch design | `STITCH_DESIGN.md` |
| STEP 3 | Database + migration | `SPRINT_ARCHITECTURE.md` §3, plan Phase A |
| STEP 4 | Backend MVC | `MVC_MAPPING.md`, plan Phase B |
| STEP 5 | Frontend MVC + dashboard integration | `SPRINT_ARCHITECTURE.md` §6, plan Phase C |
| STEP 6 | Validation | `SPRINT_ARCHITECTURE.md` §7 |
| STEP 7 | Testing | `SPRINT_IMPLEMENTATION_PLAN.md` Phase D |
| STEP 8 | Screenshots | `SPRINT_IMPLEMENTATION_PLAN.md` "Screenshots planned" |
| STEP 9 | PDF | `SPRINT_IMPLEMENTATION_PLAN.md` Phase E |

## Rebuild (after implementation)
```
# from project root, with backend venv + frontend dev server running:
backend\.venv\Scripts\python.exe docs\tools\capture_code_screenshots.py        # MVC code shots
backend\.venv\Scripts\python.exe docs\tools\capture_screenshots_sprint05.py    # UI/API shots (added at STEP 8)
backend\.venv\Scripts\python.exe docs\tools\build_pdf.py 5                      # -> sprint-05-company-module.pdf
```
