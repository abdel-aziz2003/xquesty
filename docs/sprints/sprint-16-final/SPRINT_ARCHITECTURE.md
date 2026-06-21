# Sprint 16 — Final Architecture Overview

XQuesty is a full-stack, MVC-structured AI recruiting platform: **FastAPI** +
**SQLAlchemy/Alembic** on **Supabase PostgreSQL**, and a **React (Vite) +
Tailwind v4** frontend, designed Stitch-first on a single brand system.

## Layered architecture
![Layered MVC architecture](screenshots/02-architecture-overview.png)

- **Frontend MVC** — Views (React pages/components + the shared `components/dashboard/`
  shell), Controllers (`App.jsx` routes, `RequireAuth`, the role dispatcher
  `Dashboard.jsx`, the `recruiterChrome`/`candidateChrome`/`adminChrome` nav configs,
  and event/submit handlers), Models (`services/*Api.js` over one axios instance
  with Bearer + refresh interceptors; `AuthContext` state).
- **Backend MVC** — Controllers (`routers/*.py` HTTP + role guards → `services/*.py`
  business rules), Models (`models/*.py` ORM + `schemas/*.py` Pydantic), persisted
  via Alembic to Supabase.
- **Cross-cutting** — JWT auth + `require_role`; `/files` static serving for CV
  uploads; a public, unauthenticated surface for shared job links; best-effort
  in-app notifications fired from domain events.

## Database (12 tables)
![Database tables](screenshots/03-db-tables.png)

Single Alembic head `6e3bd8c7df68` (11 migrations, no divergence). Relationship
spine: `users` → role profiles → `company_profiles` → `job_offers` →
`applications` → `interviews`; plus `cvs`, `matching_scores`, `job_offer_links`,
`notifications`.

## API surface (43 paths)
![API endpoints](screenshots/04-api-endpoints.png)

13 routers mounted in `app/main.py`: auth, candidate, recruiter, company, jobs,
applications, cvs, matching, public, dashboard, interviews, notifications, admin.

## Roles & access
- **candidate** — profile, CV, applications, recommendations, interviews (view),
  notifications.
- **recruiter** — company, jobs, applicants + status, matching, interviews, public
  links, dashboard, notifications.
- **admin** — platform stats, user enable/disable, all jobs/companies (seeded; no
  self-registration).
- **public** — view a shared job + apply, no account.

## Quality gates (this sprint)
- 225/225 backend checks pass across 13 suites.
- Frontend builds; lint clean.
- One Alembic head; 43 documented endpoints.
