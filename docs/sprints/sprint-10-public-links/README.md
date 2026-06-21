# Sprint 10 — Public Job Links (index)

Recruiters share a **public link** to a job offer; anyone can view it and apply
**without an account**. Public applications appear in the recruiter's applicant
list alongside platform applications.

## Documents
- `SPRINT_ARCHITECTURE.md` · `SPRINT_FOLDER_STRUCTURE.md` · `SPRINT_IMPLEMENTATION_PLAN.md`
- `STITCH_DESIGN.md` (public job page desktop + mobile) · `MVC_MAPPING.md` · `SPRINT_REPORT.md`
- `sprint-10-public-links.pdf`

## New table (`job_offer_links`)
`id` (UUID), `job_offer_id` (FK→job_offers, **unique**), `slug` (unique), `is_active`, `created_at`.

## Applications change (additive, safe)
`applications.candidate_id` is now **nullable**; added `applicant_name`,
`applicant_email`, `source` (`platform`|`public`). Existing platform flow unchanged
(regression-tested 20/20).

## Endpoints
- `POST /jobs/{id}/public-link` (recruiter, owns job) → `{slug, path}`
- `GET /public/jobs/{slug}` (PUBLIC, no auth) → sanitized job view
- `POST /public/jobs/{slug}/apply` (PUBLIC, no auth) → anonymous application

## Rules
One link per job (idempotent create). Public view hides recruiter internals.
Closed jobs / unknown slugs → 404. Public apply requires name + valid email.

## Rebuild
```
backend\.venv\Scripts\python.exe docs\tools\capture_code_screenshots.py
backend\.venv\Scripts\python.exe docs\tools\capture_db_tables.py
backend\.venv\Scripts\python.exe docs\tools\build_pdf.py 10
```

## Upgrade — Regenerate links & role-aware apply

Public links can be regenerated, anonymous applies are de-duplicated by email, and
the public apply experience adapts to the viewer (guest / candidate / recruiter /
admin) with a return-to-job auth flow.
