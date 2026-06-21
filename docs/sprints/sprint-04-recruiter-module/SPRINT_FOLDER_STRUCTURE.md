# Sprint 4 — Folder Structure (Recruiter Module)

**NEW** = created this sprint, **EDIT** = modified. Touches BOTH backend and
frontend, mirroring the Sprint 3 Candidate Module.

## Backend

```
backend/
└── app/
    ├── main.py                       EDIT  include the recruiter router
    ├── models/
    │   ├── __init__.py               EDIT  import RecruiterProfile (Alembic visibility)
    │   ├── user.py                   EDIT  add one-to-one back-ref: recruiter_profile
    │   └── recruiter.py              NEW   RecruiterProfile model (recruiter_profiles table)
    ├── schemas/
    │   └── recruiter.py              NEW   RecruiterProfileCreate / Update / Out
    ├── services/
    │   └── recruiter_service.py      NEW   get / create / update + 404/409 rules
    ├── routers/
    │   └── recruiter.py              NEW   GET/POST/PUT /recruiter/profile
    └── core/
        ├── deps.py                   (reused) require_role("recruiter")
        └── database.py               (reused) Base, get_db
alembic/
└── versions/
    └── 141bf9bea204_create_recruiter_profiles_table.py   NEW  migration
backend/check_recruiter_api.py        NEW   end-to-end API test (stdlib)
```

**No new backend dependencies.**

## Frontend

```
frontend/
└── src/
    ├── App.jsx                       EDIT  add protected route /recruiter/profile
    ├── pages/
    │   ├── Dashboard.jsx             EDIT  now a ROLE DISPATCHER -> Candidate/Recruiter dashboard
    │   ├── RecruiterDashboard.jsx    NEW   professional SaaS recruiter dashboard (Stitch-first)
    │   └── RecruiterProfile.jsx      NEW   page: load profile, choose create/edit, render form
    ├── components/
    │   ├── recruiter/
    │   │   └── RecruiterProfileForm.jsx  NEW  controlled form: fields, validation, submit
    │   └── dashboard/                (shared, introduced Sprint 3) reused by the recruiter dashboard
    │       ├── DashboardLayout.jsx   responsive shell: sidebar / topbar / drawer / bottom-nav
    │       ├── DashboardWidgets.jsx  StatCard, ProgressRing, CompletionCard, QuickActionTile…
    │       └── DashboardIcons.jsx    inline SVG icon set (no icon library)
    └── services/
        └── recruiterApi.js          NEW   getMyProfile/createProfile/updateProfile
```

> **Dashboard redesign (Stitch-first).** The placeholder dashboard was replaced
> by a professional Recruiter Dashboard; see `STITCH_DESIGN.md`. `Dashboard.jsx`
> is now a role dispatcher so **each role has its own dashboard**; the
> `components/dashboard/` shell is shared with Sprint 3.

**No new frontend dependencies.** `recruiterApi.js` reuses the axios instance
from `services/authApi.js` (Bearer + refresh inherited).

## MVC at a glance (Sprint 4)

| Layer | Backend | Frontend |
|-------|---------|----------|
| **Model** | `models/recruiter.py`, `schemas/recruiter.py`, the migration | `services/recruiterApi.js` |
| **View** | — | `pages/RecruiterProfile.jsx`, `components/recruiter/RecruiterProfileForm.jsx` |
| **Controller** | `routers/recruiter.py`, `services/recruiter_service.py`, `core/deps.py` (reused), `main.py` | form submit handler, `App.jsx` route, Dashboard "My Recruiter Profile" nav |

## What imports what (create/edit happy path)
```
RecruiterProfile.jsx
  ├─ on mount ─► recruiterApi.getMyProfile()  GET /recruiter/profile
  │                 200 -> edit (prefill) | 404 -> create (empty)
  └─ renders ─► RecruiterProfileForm
                   └─ on submit ─► recruiterApi.createProfile()  POST  (create)
                                 └ recruiterApi.updateProfile()  PUT   (edit)

routers/recruiter.py
  └─ Depends(require_role("recruiter")) ─► recruiter_service ─► RecruiterProfile (DB)
```

## File count for Sprint 4
| Area | New | Edited |
|------|-----|--------|
| Backend code | 4 (`recruiter.py` model, schema, service, router) + 1 migration + 1 test | `main.py`, `models/__init__.py`, `models/user.py` |
| Frontend code | 3 profile (`RecruiterProfile.jsx`, `RecruiterProfileForm.jsx`, `recruiterApi.js`) + 1 dashboard (`RecruiterDashboard.jsx`; reuses the shared `components/dashboard/` shell from Sprint 3) | `App.jsx`, `Dashboard.jsx` (→ role dispatcher) |
