# Sprint 7 — Report (Applications)

> **Outcome:** Candidates apply to jobs and track status; recruiters review
> applicants and advance them. **20/20 API tests pass; frontend builds clean.**

## 1. What shipped
| Capability | How |
|------------|-----|
| Apply | `POST /applications` (409 duplicate, 404 no job) |
| Track | `GET /applications/me` (nested job) → My Applications page |
| Withdraw | `DELETE /applications/{id}` (owner) |
| Review applicants | `GET /applications/job/{job_id}` (recruiter owns job) |
| Advance status | `PUT /applications/{id}/status` |

## 2. Database
`applications` (FK→users + job_offers, UNIQUE candidate+job), migration `af4003d631e7`.
![applications table](screenshots/01-applications-table.png)

## 3. Backend
`models/application.py`, `schemas/application.py`, `services/application_service.py`,
`routers/application.py` (+ main/__init__ edits).
![Applications API](screenshots/02-applications-api.png)

## 4. Frontend
`CandidateApplications.jsx`, `ApplyJob.jsx`, `RecruiterApplications.jsx`;
`services/applicationApi.js`; `utils/applicationFormat.js`; `candidateChrome.js`.
![Stitch — candidate apps](screenshots/09-stitch-candidate-apps-desktop.png)
![Stitch — applicants](screenshots/11-stitch-recruiter-applicants-desktop.png)

## 5. Testing
`backend/check_applications_api.py` — **20/20 passed**: auth (401, candidate-only
403), apply (201) + nested job, duplicate (409), unknown job (404), candidate list,
recruiter applicants + `candidate_email`, ownership (403), status update + bad
status (422), other-recruiter status (403), withdraw (204→gone). `npm run build` clean.

## 6. MVC flow
![MVC flow](screenshots/08-applications-mvc-flow.png)

## 7. Problems & fixes
- **Stale `--reload` server.** The dev server served an old app after edits; the
  fix is to restart uvicorn (no-reload) before running the API test. Re-run → 20/20.
- **Rich candidate list.** `ApplicationOut` nests the job so the candidate list
  shows job title/location without N+1 calls; `candidate_email` is attached for the
  recruiter view.

## 8. Verification checklist
- [x] `applications` table + migration (FKs + UNIQUE candidate+job)
- [x] candidate apply/list/withdraw + recruiter list/status endpoints
- [x] duplicate 409; ownership 403; status 422 enforced
- [x] React pages wired into candidate + recruiter portals
- [x] 20/20 API tests; frontend build clean
- [x] docs + Stitch chapter + MVC mapping + screenshots + PDF

## 9. Notes / deferred
- Match % shown in the applicants design is a placeholder until Sprint 9.
- A candidate-facing job browse page (to reach `/jobs/:id/apply`) arrives with
  public links (Sprint 10) / candidate dashboard recommendations (Sprint 12).

## Upgrade — Applications (report)

Recruiters now see enriched applicants with live matching scores, update status,
and open a privacy-gated candidate-details page. Verified by `check_upgrade_api.py`
(applicants list has score + email; status update; candidate details list the
application; recruiter B blocked 403) plus original `check_applications_api.py`
(20/20). Frontend build + lint clean.

<!-- UPGRADE-RDJA -->
## Migration & environment note (upgrade)

- **Migration `b2d4f6a8c1e3`** — *this* upgrade: `recruiter_profiles.profile_picture_url`
  + `gender`; `job_offers.is_active` (server_default true) + `archived_at`;
  `job_offer_links.regenerated_at`; `archived` added to the job status set.
- **Migration `57d9ab212763`** — added by **concurrent Sprint 17 (admin control
  center)** work, chained *after* `b2d4f6a8c1e3`. The chain is clean and linear
  (`a1c2e3f4d5b6 -> b2d4f6a8c1e3 -> 57d9ab212763`, single head).
- A **stale uvicorn on port 8125** runs an older code snapshot — **ignore it**.
  Always test against a **fresh** server started from the current code (we used 8127).
