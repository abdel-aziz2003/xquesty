# Sprint 10 — Folder Structure (Public Job Links)

## Backend
```
backend/app/
├── main.py                          EDIT  include link_router + public_router
├── models/__init__.py               EDIT  import JobOfferLink
├── models/job_link.py               NEW   JobOfferLink ORM
├── models/application.py            EDIT  candidate_id nullable + applicant_name/email/source
├── schemas/public.py                NEW   JobLinkOut / PublicJobOut / PublicApplicationCreate
├── schemas/application.py           EDIT  expose applicant_name/email/source; candidate_id optional
├── services/public_service.py       NEW   create_or_get_link / get_public_job / public_apply
├── services/application_service.py  EDIT  candidate_email falls back to applicant_email
└── routers/public.py                NEW   link_router (recruiter) + public_router (no auth)
alembic/versions/372e84fba0bf_*.py    NEW   job_offer_links + applications columns
backend/check_public_api.py          NEW   end-to-end test (stdlib)
```

## Frontend
```
frontend/src/
├── App.jsx                          EDIT  PUBLIC route /public/jobs/:slug (outside RequireAuth)
├── pages/
│   ├── PublicJob.jsx                NEW   public job page (no app chrome)
│   └── JobOfferDetails.jsx          EDIT  "Share link" button + copied-URL banner
├── components/public/PublicApplicationForm.jsx   NEW  anonymous apply form
└── services/publicApi.js            NEW   public API client
```

## MVC at a glance
| Layer | Backend | Frontend |
|-------|---------|----------|
| Model | `models/job_link.py`, `schemas/public.py`, migration | `services/publicApi.js` |
| View | — | `PublicJob.jsx`, `PublicApplicationForm.jsx` |
| Controller | `routers/public.py`, `services/public_service.py`, `main.py` | `App.jsx` public route, Share handler |

## Upgrade — files touched (Public Links)

```
backend/app/services/public_service.py  regenerate_link, dup-by-email guard, availability
backend/app/routers/public.py           PUT /jobs/{id}/public-link/regenerate
backend/app/schemas/public.py           JobLinkOut.regenerated_at; PublicJobOut status/is_active
backend/app/models/job_link.py          regenerated_at
frontend/src/components/public/PublicApplicationFlow.jsx   (NEW, role-aware)
frontend/src/components/recruiter/JobPublicLinkCard.jsx    (NEW)
frontend/src/pages/PublicJob.jsx        uses PublicApplicationFlow
frontend/src/pages/Register.jsx         honours return URL (state.from)
frontend/src/services/publicApi.js      regeneratePublicLink
```
