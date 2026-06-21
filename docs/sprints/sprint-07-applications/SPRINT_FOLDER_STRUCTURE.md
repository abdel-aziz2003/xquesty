# Sprint 7 — Folder Structure (Applications)

## Backend
```
backend/app/
├── main.py                          EDIT  include applications router
├── models/__init__.py               EDIT  import Application
├── models/application.py            NEW   Application ORM (+ job/candidate rels)
├── schemas/application.py           NEW   Create/StatusUpdate/Out (nested job)
├── services/application_service.py  NEW   apply/list/withdraw/list-for-job/update-status
└── routers/application.py           NEW   /applications endpoints
alembic/versions/af4003d631e7_create_applications_table.py   NEW
backend/check_applications_api.py    NEW   end-to-end test (stdlib)
```

## Frontend
```
frontend/src/
├── App.jsx                          EDIT  routes: /applications/me, /jobs/:id/apply, /jobs/:id/applicants
├── pages/
│   ├── CandidateApplications.jsx    NEW   candidate "My Applications"
│   ├── ApplyJob.jsx                 NEW   candidate apply form
│   ├── RecruiterApplications.jsx    NEW   recruiter applicants + status select
│   ├── CandidateDashboard.jsx       EDIT  "My Applications" -> /applications/me
│   └── JobOfferDetails.jsx          EDIT  "View Applicants" -> /jobs/:id/applicants
├── components/dashboard/candidateChrome.js   NEW  candidate nav config
├── services/applicationApi.js       NEW   application API client
└── utils/applicationFormat.js       NEW   status badges + status list
```

## MVC at a glance
| Layer | Backend | Frontend |
|-------|---------|----------|
| Model | `models/application.py`, `schemas/application.py`, migration | `services/applicationApi.js` |
| View | — | `CandidateApplications.jsx`, `ApplyJob.jsx`, `RecruiterApplications.jsx` |
| Controller | `routers/application.py`, `services/application_service.py`, `deps.py`, `main.py` | `candidateChrome.js`, submit/status handlers, `App.jsx` routes |

## Upgrade — files touched (Applications)

```
backend/app/services/application_service.py  list_applicants_for_job (enriched)
backend/app/services/recruiter_service.py    get_candidate_for_recruiter
backend/app/schemas/job.py                   ApplicantOut
backend/app/schemas/recruiter.py             RecruiterCandidateDetailOut (+ application item)
backend/app/routers/job.py                   GET /jobs/{id}/applications, /matching
backend/app/routers/recruiter.py             GET /recruiter/candidates/{id}
frontend/src/components/recruiter/ApplicantsList.jsx        (NEW)
frontend/src/components/recruiter/ApplicantMatchCard.jsx    (NEW)
frontend/src/pages/RecruiterCandidateDetailsPage.jsx       (NEW)
frontend/src/services/jobApi.js / recruiterApi.js          (new calls)
```
