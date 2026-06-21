# XQuesty

**XQuesty** is an intelligent recruitment platform that connects candidates and
recruiters, with AI-assisted CV/job matching.

> Built **sprint by sprint** (0–16) as a guided project. Every sprint ships
> working code **and** a full course-style PDF in `docs/`. **Status: all 16
> sprints complete** — 12 DB tables, 13 API modules (43 endpoints), 225 backend
> checks passing, frontend build + lint clean. See
> [`docs/sprints/sprint-16-final/`](docs/sprints/sprint-16-final/) for the final
> report, deployment & environment guides.

## Features
Auth (JWT, 3 roles) · candidate & recruiter profiles · companies · job offers ·
applications (incl. **public, no-account apply** via share links) · CV upload +
skill/experience parsing · **rule-based AI matching** · live recruiter & candidate
dashboards · interview scheduling · in-app notifications · admin panel. UI is
Stitch-designed on one brand system (violet/emerald, Inter), responsive
desktop + mobile.

## Tech Stack

| Layer      | Technology                          |
|------------|-------------------------------------|
| Frontend   | React + Vite + Tailwind CSS v4      |
| Backend    | FastAPI (Python 3.12)               |
| Database   | Supabase PostgreSQL                 |
| ORM        | SQLAlchemy 2.0                      |
| Migrations | Alembic                             |
| Auth       | JWT (access + refresh)              |
| Validation | Pydantic v2                         |

## Repository Layout

```
xquesty/
├── backend/    FastAPI application + Alembic migrations
├── frontend/   React + Vite app
└── docs/       Architecture docs + per-sprint guides & PDFs
```

## Quick Start (after Sprint 0)

```bash
# Backend
cd backend
py -3.12 -m venv .venv
.venv\Scripts\activate         # Windows PowerShell
pip install -r requirements.txt
uvicorn app.main:app --reload  # -> http://localhost:8000/docs

# Frontend
cd frontend
npm install
npm run dev                    # -> http://localhost:5173
```

## Windows Installation & Startup

On Windows you don't need to run those commands by hand — the project ships
**one-click batch scripts** in the repository root. A new developer can clone the
repo and be running in two double-clicks.

### `install.bat` — one-time setup
Double-click **`install.bat`** (or run it from a terminal). It does everything
the manual Quick Start does, with checks and clear errors at each step:

1. **Verifies Python** is installed (stops with install instructions if not).
2. **Verifies Node.js + npm** are installed (stops with instructions if not).
3. **Backend:** creates `backend\.venv` (if missing), activates it, upgrades
   `pip`, installs `requirements.txt`, and runs **Alembic migrations**
   (`alembic upgrade head`). On a fresh clone it also seeds `backend\.env` from
   `backend\.env.example` so you know which DB credentials to fill in.
4. **Frontend:** runs `npm install` in `frontend\`.
5. **Verifies** the backend dependencies import, `frontend\node_modules` exists,
   and the database is at the latest migration.
6. Prints **`Installation completed successfully`**.

> The script is **idempotent** — re-running it reuses the existing venv and only
> installs what's missing. If migrations can't reach the database, install still
> finishes and tells you exactly how to apply them after editing `backend\.env`.

### Startup scripts
| Script | What it does |
|--------|--------------|
| **`run-backend.bat`** | Activates `backend\.venv` and starts the FastAPI server (uvicorn) on http://localhost:8000 (docs at `/docs`). |
| **`run-frontend.bat`** | Starts the Vite dev server on http://localhost:5173. |
| **`run-all.bat`** | Opens **two** terminal windows and launches the backend **and** frontend at the same time. |

Typical first run:

```bat
install.bat        :: one-time setup (Python/Node checks, deps, migrations)
run-all.bat        :: starts backend + frontend together
```

See **Sprint 0 — Architecture & Project Setup**
([`docs/sprints/sprint-00-architecture/`](docs/sprints/sprint-00-architecture/))
for the full "Windows Installation & Startup" walkthrough with screenshots.

## Documentation

Start at [`docs/README.md`](docs/README.md). Each sprint has its own folder
under `docs/sprints/` containing architecture, implementation plan, report,
screenshots, and a generated PDF.

## Sprint Roadmap (all complete ✅)

| # | Sprint | # | Sprint |
|---|--------|---|--------|
| 0 | Architecture & setup | 9 | AI Matching Engine |
| 1 | Landing page | 10 | Public Job Links |
| 2 | Authentication | 11 | Recruiter Dashboard (live stats) |
| 3 | Candidate Module | 12 | Candidate Dashboard (live stats) |
| 4 | Recruiter Module | 13 | Interview Management |
| 5 | Company Module | 14 | Notifications |
| 6 | Job Offers | 15 | Admin Panel |
| 7 | Applications | 16 | Testing, Optimization & Deployment |
| 8 | CV Upload & Parsing | | |

Each sprint folder under `docs/sprints/` has README, architecture, folder
structure, implementation plan, MVC mapping, Stitch design, report, screenshots,
and a generated PDF (`sprint-XX-*.pdf`).

## Admin

Admins can't self-register. Seed one:
```
backend\.venv\Scripts\python.exe backend\seed_admin.py     # admin@xquesty.com / Admin!2345
```

## Verify everything
```
# backend suites (server running): 225 checks across 13 suites
for f in backend/check_*.py; do backend\.venv\Scripts\python.exe "$f" http://127.0.0.1:8000; done
backend\.venv\Scripts\python.exe docs\tools\build_pdf.py all   # rebuild all PDFs
```
