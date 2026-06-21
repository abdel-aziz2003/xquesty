# Sprint 3 — Folder Structure (Candidate Module)

**NEW** = created this sprint, **EDIT** = modified. This sprint touches BOTH
backend and frontend. Files marked NEW do not exist yet — this is the plan.

## Backend

```
backend/
└── app/
    ├── main.py                       EDIT  include the candidate router
    ├── models/
    │   ├── __init__.py               EDIT  import CandidateProfile (so Alembic sees it)
    │   ├── user.py                   EDIT  add one-to-one back-reference: candidate_profile
    │   └── candidate.py              NEW   CandidateProfile model (candidate_profiles table)
    ├── schemas/
    │   └── candidate.py              NEW   CandidateProfileCreate / Update / Out
    ├── services/
    │   └── candidate_service.py      NEW   get / create / update profile + 404/409 rules
    ├── routers/
    │   └── candidate.py              NEW   GET/POST/PUT /candidate/profile, GET /{id}
    └── core/
        ├── deps.py                   (reused) get_current_user, require_role("candidate")
        └── database.py               (reused) Base, get_db
alembic/
└── versions/
    └── xxxx_create_candidate_profiles.py   NEW  migration (auto-generated, reviewed)
```

**No new backend dependencies.** UUID is built into SQLAlchemy 2.0
(`sqlalchemy.Uuid`) and PostgreSQL.

## Frontend

```
frontend/
└── src/
    ├── App.jsx                       EDIT  add protected route /candidate/profile
    ├── pages/
    │   ├── Dashboard.jsx             EDIT  now a ROLE DISPATCHER -> Candidate/Recruiter dashboard
    │   ├── CandidateDashboard.jsx    NEW   professional SaaS candidate dashboard (Stitch-first)
    │   └── CandidateProfile.jsx      NEW   page: load profile, choose create/edit, render form
    ├── components/
    │   ├── candidate/
    │   │   └── CandidateProfileForm.jsx  NEW  controlled form: fields, client validation, submit
    │   └── dashboard/                NEW   shared dashboard shell (reused by recruiter, Sprint 4)
    │       ├── DashboardLayout.jsx   NEW   responsive shell: sidebar / topbar / drawer / bottom-nav
    │       ├── DashboardWidgets.jsx  NEW   StatCard, ProgressRing, CompletionCard, QuickActionTile…
    │       └── DashboardIcons.jsx    NEW   inline SVG icon set (no icon library)
    └── services/
        └── candidateApi.js          NEW   getMyProfile/createProfile/updateProfile/getProfileById
```

> **Dashboard redesign (Stitch-first).** The placeholder dashboard was replaced
> by a professional Candidate Dashboard; see `STITCH_DESIGN.md`. `Dashboard.jsx`
> is now a role dispatcher so **each role has its own dashboard**.

**No new frontend dependencies.** `candidateApi.js` reuses the axios instance
from `services/authApi.js`, so the Bearer-token + refresh-on-401 interceptors are
inherited automatically.

## MVC at a glance (Sprint 3)

| Layer | Backend | Frontend |
|-------|---------|----------|
| **Model** | `models/candidate.py`, `schemas/candidate.py`, the migration | `services/candidateApi.js` |
| **View** | — | `pages/CandidateProfile.jsx`, `components/candidate/CandidateProfileForm.jsx` |
| **Controller** | `routers/candidate.py`, `services/candidate_service.py`, `core/deps.py` (reused), `main.py` | form submit handler, `App.jsx` route, Dashboard "My Profile" nav |

## What imports what (create/edit happy path)
```
CandidateProfile.jsx
  ├─ on mount  ─► candidateApi.getMyProfile()  GET /candidate/profile
  │                 200 -> edit mode (prefill) | 404 -> create mode (empty)
  └─ renders  ─► CandidateProfileForm
                    └─ on submit ─► candidateApi.createProfile()  POST  (create)
                                  └ candidateApi.updateProfile()  PUT   (edit)
                       (axios instance attaches Bearer token; refreshes on 401)

routers/candidate.py
  └─ Depends(require_role("candidate")) ─► candidate_service ─► CandidateProfile (DB)
```

## File count for Sprint 3
| Area | New | Edited |
|------|-----|--------|
| Backend code | 4 (`candidate.py` model, schema, service, router) + 1 migration | `main.py`, `models/__init__.py`, `models/user.py` |
| Frontend code | 3 profile (`CandidateProfile.jsx`, `CandidateProfileForm.jsx`, `candidateApi.js`) + 4 dashboard (`CandidateDashboard.jsx`, `dashboard/DashboardLayout.jsx`, `dashboard/DashboardWidgets.jsx`, `dashboard/DashboardIcons.jsx`) | `App.jsx`, `Dashboard.jsx` (→ role dispatcher) |

Each file is explained in `MVC_MAPPING.md` (by MVC role) and, after
implementation, in `SPRINT_REPORT.md`.
