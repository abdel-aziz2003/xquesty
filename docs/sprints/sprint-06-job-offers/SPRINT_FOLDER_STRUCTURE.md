# Sprint 6 — Folder Structure (Job Offers)

**NEW** = created, **EDIT** = modified.

## Backend
```
backend/app/
├── main.py                      EDIT  include the jobs router
├── models/
│   ├── __init__.py              EDIT  import JobOffer
│   ├── company.py               EDIT  add one-to-many back-ref: jobs
│   └── job.py                   NEW   JobOffer model (job_offers table)
├── schemas/job.py               NEW   JobOfferCreate/Update/Out + validators
├── services/job_service.py      NEW   list/get/create/update/delete + ownership
└── routers/job.py               NEW   /jobs CRUD + GET /jobs/{id}
alembic/versions/5fabeed41876_create_job_offers_table.py   NEW  migration
backend/check_jobs_api.py        NEW   end-to-end API test (stdlib)
```

## Frontend
```
frontend/src/
├── App.jsx                      EDIT  add /jobs, /jobs/new, /jobs/:id, /jobs/:id/edit
├── pages/
│   ├── RecruiterDashboard.jsx   EDIT  Job Postings nav + Post/Create Job -> /jobs(/new)
│   ├── JobOffers.jsx            NEW   list + status filters
│   ├── JobOfferForm.jsx         NEW   create/edit form
│   └── JobOfferDetails.jsx      NEW   job detail view
├── components/dashboard/
│   └── recruiterChrome.js       NEW   shared recruiter nav config + makeGo()
├── services/jobApi.js           NEW   job API client
└── utils/jobFormat.js           NEW   status badge + salary formatting helpers
```
Reuses the shared `components/dashboard/` shell (DashboardLayout, widgets, icons).

## MVC at a glance
| Layer | Backend | Frontend |
|-------|---------|----------|
| Model | `models/job.py`, `schemas/job.py`, migration | `services/jobApi.js` |
| View | — | `pages/JobOffers.jsx`, `JobOfferForm.jsx`, `JobOfferDetails.jsx` (+ shell) |
| Controller | `routers/job.py`, `services/job_service.py`, `deps.py` (reused), `main.py` | `recruiterChrome.js` (nav), form submit handlers, `App.jsx` routes |

## File count
| Area | New | Edited |
|------|-----|--------|
| Backend | 4 (model, schema, service, router) + migration + test | main.py, models/__init__.py, models/company.py |
| Frontend | 6 (3 pages, jobApi, recruiterChrome, jobFormat) | App.jsx, RecruiterDashboard.jsx |

## Upgrade — files touched (Job Offers)

```
backend/app/models/job.py            is_active + archived_at
backend/app/schemas/job.py           STATUSES += archived; Out fields; ApplicantOut
backend/app/services/job_service.py  _attach_meta, auto-link, disable/enable/archive
backend/app/routers/job.py           recruiter/me, disable, enable, archive, applications, matching
frontend/src/pages/JobOffers.jsx     management actions (copy link, disable, archive)
frontend/src/pages/JobOfferDetails.jsx  link card + applicants + disable/archive
frontend/src/components/recruiter/JobPublicLinkCard.jsx   (NEW)
frontend/src/services/jobApi.js      disableJob/enableJob/archiveJob/listJobApplicants
```
