# MVC Chapter — Sprint 16: Project-wide MVC Summary

A consolidated view of how XQuesty classifies every layer. Per-sprint
`MVC_MAPPING.md` files hold the file-by-file detail; this is the whole-project map.

## Model
**Backend** — `app/models/*.py` (SQLAlchemy ORM: user, candidate, recruiter,
company, job, application, cv, matching, job_link, interview, notification) and
`app/schemas/*.py` (Pydantic in/out, incl. dashboard/admin/public); Alembic
migrations persist them to Supabase.
**Frontend** — `src/services/*Api.js` (data access over one axios instance with
Bearer + refresh interceptors) and `src/context/AuthContext.jsx` (auth state).

## View
**Frontend only** — `src/pages/*` (landing, auth, role dashboards, profiles,
jobs, applications, CV, matching, interviews, notifications, admin, public job)
and `src/components/*` (per-domain components + the shared `components/dashboard/`
shell: `DashboardLayout`, widgets, icons, `NotificationBell`).

## Controller
**Backend** — `app/routers/*.py` (HTTP + role/ownership guards) delegating to
`app/services/*.py` (business rules: existence/ownership/validation, scoring,
parsing, aggregation, notifications). `core/deps.py` provides `get_current_user`
and `require_role`. `app/main.py` is the composition root.
**Frontend** — `src/App.jsx` (route table, public vs protected), `RequireAuth`
(guard), `Dashboard.jsx` (role dispatcher → candidate/recruiter/admin), the
`recruiterChrome`/`candidateChrome`/`adminChrome` nav configs, and per-page
submit/click handlers.

## End-to-end example (apply → notify)
```
VIEW ApplyJob -> MODEL applicationApi.applyToJob -> CONTROLLER routers/application
  -> CONTROLLER application_service.apply (404/409) -> MODEL Application (INSERT)
  -> CONTROLLER notification_service.notify(recruiter) -> MODEL Notification
  -> VIEW CandidateApplications / recruiter NotificationBell reflect it
```

## Discipline kept across all 16 sprints
- Routers never hold business rules; services never speak HTTP.
- Views never call axios directly — always through a `*Api.js` Model.
- Ownership/identity always derived from the JWT, never client input.
- Every code change shipped with docs + screenshots + a regenerated PDF.
