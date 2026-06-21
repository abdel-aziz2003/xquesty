# Sprint 7 — Architecture (Applications)

> **Goal:** Candidates apply to jobs; recruiters review applicants and advance
> their status. Adds the `applications` table, a `/applications` API, and React
> pages for both roles.

**Builds on:** Sprint 6 (jobs), Sprint 3/4 (candidate/recruiter), Sprint 2 (auth).

## 1. Database — `applications`
| Column | Type | Constraints | Why |
|--------|------|-------------|-----|
| `id` | UUID | PK | application id |
| `candidate_id` | Integer | FK→users.id, CASCADE, indexed | the applicant |
| `job_offer_id` | UUID | FK→job_offers.id, CASCADE, indexed | the job applied to |
| `status` | String(20) | NOT NULL, default `applied` | applied/reviewing/shortlisted/rejected/accepted |
| `cover_letter` | Text | nullable | optional message |
| `created_at`/`updated_at` | DateTime(tz) | server defaults | audit |

**UNIQUE (candidate_id, job_offer_id)** enforces "one application per candidate per
job" at the DB level (the API returns 409 on duplicate). Migration `af4003d631e7`.

![applications table](screenshots/01-applications-table.png)

## 2. Backend layered design
```
routers/application.py -> services/application_service.py -> models/application.py
                                                          (relationships: job, candidate)
shaped by schemas/application.py (Create/StatusUpdate/Out incl. nested job + candidate_email)
guarded by core/deps.py (require_role candidate / recruiter)
```

## 3. API endpoints
![Applications API](screenshots/02-applications-api.png)

| Method | Path | Role | Returns |
|--------|------|------|---------|
| POST | `/applications` | candidate | `201` · `404` no job · `409` duplicate |
| GET | `/applications/me` | candidate | `200 [ApplicationOut]` (nested job) |
| DELETE | `/applications/{id}` | candidate | `204` · `403`/`404` |
| GET | `/applications/job/{job_id}` | recruiter | `200` · `403` not owner · `404` |
| PUT | `/applications/{id}/status` | recruiter | `200` · `403`/`404` · `422` bad status |

`ApplicationOut` nests the `job` (so the candidate list shows job title/company
without extra calls) and carries `candidate_email` (populated by the service) for
the recruiter applicants view.

## 4. Frontend
```
/applications/me        CandidateApplications   (list + status filter + withdraw)
/jobs/:id/apply         ApplyJob                (cover-letter form)
/jobs/:id/applicants    RecruiterApplications   (applicants + status select)
services/applicationApi.js   apply/listMine/withdraw/listForJob/updateStatus
utils/applicationFormat.js   status badge classes + status list
```
Candidate pages use the candidate shell (`candidateChrome`); the recruiter
applicants page uses the recruiter shell. Job details gains a **View Applicants**
button; the candidate dashboard **My Applications** routes here.

## 5. Validation & security
`status` ∈ {applied,reviewing,shortlisted,rejected,accepted} (422 otherwise).
Apply requires the **candidate** role; review/list/status require the **recruiter**
role and ownership of the job. Ownership/identity always from the token.

## 6. Exit criteria
- [x] `applications` table + migration (FKs, UNIQUE candidate+job)
- [x] candidate apply/list/withdraw + recruiter list/status endpoints
- [x] one-per-job enforced (409); ownership enforced (403)
- [x] React pages for both roles wired into the portals
- [x] 20/20 API tests; frontend builds clean
- [x] docs + Stitch + MVC + screenshots + PDF

## Upgrade — Applicants, matching & candidate details

- **Enriched applicants.** `GET /jobs/{id}/applications` (owner-only) returns
  `ApplicantOut`: candidate avatar/name/email/headline/location, CV link, status,
  source, applied date and the **live matching score** (+ explanation), ranked.
  Implemented in `application_service.list_applicants_for_job`.
- **Matching alias.** `GET /jobs/{id}/matching` mirrors `/matching/job/{id}`.
- **Candidate details for recruiter.** `GET /recruiter/candidates/{id}` returns the
  candidate profile, skills/experience (from the latest CV), CV link and their
  application history **to this recruiter's jobs** — gated 403 unless the candidate
  applied to one of the recruiter's jobs (privacy).
- **Duplicate guard** unchanged for platform applies (409); recruiters/admins are
  still blocked from `POST /applications` by the role guard.
