# Sprint 5 — Folder Structure (Company Module)

**NEW** = created this sprint, **EDIT** = modified. Touches BOTH backend and
frontend, mirroring the Sprint 4 Recruiter Module. Files marked NEW do not exist
yet — this is the plan.

## Backend

```
backend/
└── app/
    ├── main.py                       EDIT  include the company router
    ├── models/
    │   ├── __init__.py               EDIT  import CompanyProfile (so Alembic sees it)
    │   ├── user.py                   EDIT  add one-to-one back-ref: company_profile
    │   └── company.py                NEW   CompanyProfile model (company_profiles table)
    ├── schemas/
    │   └── company.py                NEW   CompanyProfileCreate / Update / Out + validators
    ├── services/
    │   └── company_service.py        NEW   get / create / update + 404/409 rules
    ├── routers/
    │   └── company.py                NEW   GET/POST/PUT /company/profile, GET /{id}
    └── core/
        ├── deps.py                   (reused) get_current_user, require_role("recruiter")
        └── database.py               (reused) Base, get_db
alembic/
└── versions/
    └── xxxx_create_company_profiles_table.py   NEW  migration (auto-generated, reviewed)
backend/check_company_api.py          NEW   end-to-end API test (stdlib)
```

**No new backend dependencies.** UUID is built into SQLAlchemy 2.0
(`sqlalchemy.Uuid`) and PostgreSQL.

## Frontend

```
frontend/
└── src/
    ├── App.jsx                       EDIT  add protected route /company/profile
    ├── pages/
    │   ├── RecruiterDashboard.jsx    EDIT  "Company" nav + "Manage Company" quick action -> /company/profile
    │   └── CompanyProfile.jsx        NEW   page: load company, choose create/edit, render header + form
    ├── components/
    │   ├── company/
    │   │   └── CompanyProfileForm.jsx   NEW  controlled form: fields, client validation, submit
    │   └── dashboard/                (reused) DashboardLayout / Widgets / Icons shell from Sprint 3/4
    └── services/
        └── companyApi.js            NEW   getMyCompany/createCompany/updateCompany/getCompanyById
```

**No new frontend dependencies.** `companyApi.js` reuses the axios instance from
`services/authApi.js`, so the Bearer-token + refresh-on-401 interceptors are
inherited automatically. The Company Profile page renders inside the shared
`components/dashboard/` shell (sidebar + top bar) introduced in Sprint 3.

## MVC at a glance (Sprint 5)

| Layer | Backend | Frontend |
|-------|---------|----------|
| **Model** | `models/company.py`, `schemas/company.py`, the migration | `services/companyApi.js` |
| **View** | — | `pages/CompanyProfile.jsx`, `components/company/CompanyProfileForm.jsx` (+ shared `components/dashboard/` shell) |
| **Controller** | `routers/company.py`, `services/company_service.py`, `core/deps.py` (reused), `main.py` | form submit handler, `App.jsx` route, RecruiterDashboard "Company"/"Manage Company" nav |

## What imports what (create/edit happy path)
```
CompanyProfile.jsx
  ├─ on mount ─► companyApi.getMyCompany()  GET /company/profile
  │                 200 -> edit (header + prefilled form) | 404 -> create (empty)
  └─ renders ─► CompanyProfileForm
                   └─ on submit ─► companyApi.createCompany()  POST  (create)
                                 └ companyApi.updateCompany()  PUT   (edit)
                      (axios instance attaches Bearer token; refreshes on 401)

routers/company.py
  └─ Depends(require_role("recruiter")) ─► company_service ─► CompanyProfile (DB)
```

## File count for Sprint 5
| Area | New | Edited |
|------|-----|--------|
| Backend code | 4 (`company.py` model, schema, service, router) + 1 migration + 1 test | `main.py`, `models/__init__.py`, `models/user.py` |
| Frontend code | 3 (`CompanyProfile.jsx`, `CompanyProfileForm.jsx`, `companyApi.js`); reuses shared `components/dashboard/` shell | `App.jsx`, `RecruiterDashboard.jsx` |

Each file is explained in `MVC_MAPPING.md` (by MVC role) and, after
implementation, in `SPRINT_REPORT.md`.
