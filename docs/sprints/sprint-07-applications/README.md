# Sprint 7 — Applications (index)

Candidates **apply** to job offers and recruiters **review applicants** and move
them through statuses. Builds on Sprint 6 (jobs).

## Documents
- `SPRINT_ARCHITECTURE.md` · `SPRINT_FOLDER_STRUCTURE.md` · `SPRINT_IMPLEMENTATION_PLAN.md`
- `STITCH_DESIGN.md` (candidate apps + recruiter applicants) · `MVC_MAPPING.md` · `SPRINT_REPORT.md`
- `sprint-07-applications.pdf`

## Fields (`applications`)
`id` (UUID), `candidate_id` (FK→users), `job_offer_id` (FK→job_offers),
`status` (applied/reviewing/shortlisted/rejected/accepted), `cover_letter`,
`created_at`, `updated_at`. UNIQUE (candidate_id, job_offer_id).

## Endpoints
Candidate: `POST /applications`, `GET /applications/me`, `DELETE /applications/{id}`.
Recruiter: `GET /applications/job/{job_id}`, `PUT /applications/{id}/status`.

## Rules
One application per candidate per job (409 on duplicate). Withdraw is owner-only.
Recruiters only see/modify applications on **their own** jobs. Status validated.

## Rebuild
```
backend\.venv\Scripts\python.exe docs\tools\capture_code_screenshots.py
backend\.venv\Scripts\python.exe docs\tools\capture_db_tables.py
backend\.venv\Scripts\python.exe docs\tools\build_pdf.py 7
```

## Upgrade — Applicants & candidate details

The job detail page now lists applicants with their matching score, lets the
recruiter change status and open a candidate's full profile (gated to candidates
who applied to that recruiter's jobs).
