# Sprint 16 — Whole-Project Folder Structure

```
xquesty/
├── backend/
│   ├── app/
│   │   ├── main.py                 app + CORS + 13 routers + /files StaticFiles
│   │   ├── core/                   config, database (engine/SessionLocal/Base),
│   │   │                           security (JWT, bcrypt), deps (get_current_user, require_role)
│   │   ├── models/                 user, candidate, recruiter, company, job, application,
│   │   │                           cv, matching, job_link, interview, notification
│   │   ├── schemas/                Pydantic in/out per module (+ dashboard, admin, public)
│   │   ├── services/               auth, candidate, recruiter, company, job, application,
│   │   │                           cv (+cv_parser), matching, public, dashboard,
│   │   │                           interview, notification, admin
│   │   └── routers/                one per module (HTTP + role guards)
│   ├── alembic/versions/           11 migrations (head 6e3bd8c7df68)
│   ├── uploads/cvs/                stored CV files (served at /files)
│   ├── seed_admin.py               manual admin seeding
│   └── check_*.py                  13 stdlib end-to-end API test suites
├── frontend/
│   └── src/
│       ├── App.jsx                 routes (protected + public) + role dispatcher
│       ├── context/AuthContext.jsx auth state (Model)
│       ├── pages/                  landing, auth, profiles, dashboards (role),
│       │                           jobs, applications, cv, matching, interviews,
│       │                           notifications, admin, public job
│       ├── components/             landing/, candidate/, recruiter/, company/, cv/,
│       │                           interview/, matching/, public/, dashboard/ (shared shell)
│       ├── services/               *Api.js clients over one axios instance
│       └── utils/                  jobFormat, applicationFormat
└── docs/
    ├── sprints/sprint-00..16/      per-sprint docs + screenshots + PDF
    ├── architecture/               cross-cutting architecture docs
    └── tools/                      build_pdf.py, capture_code_screenshots.py,
                                    capture_db_tables.py, capture_screenshots_sprint*.py,
                                    render_final.py
```

Every sprint folder carries: README, SPRINT_ARCHITECTURE, SPRINT_FOLDER_STRUCTURE,
SPRINT_IMPLEMENTATION_PLAN, SPRINT_REPORT, MVC_MAPPING, STITCH_DESIGN, screenshots/,
and a compiled `sprint-XX-*.pdf`.
