# Sprint 0 — Architecture

> **Sprint goal:** Build the complete *foundation* of XQuesty — project
> structure, a runnable FastAPI backend, a runnable React+Vite frontend,
> one-click run scripts, and full documentation — **without** any business
> features yet (no auth, no database tables).

---

## 1. Why a "Sprint 0"

Before writing a single feature, a professional project sets up its
**skeleton**: where code lives, how it runs, how it is documented. Doing this
first means every later sprint just *drops code into a home that already
exists*. Sprint 0 produces no user-facing feature on purpose — its product is
a **solid, runnable foundation**.

## 2. What Sprint 0 establishes

| Area | Delivered in Sprint 0 |
|------|------------------------|
| Project layout | `backend/`, `frontend/`, `docs/` monorepo |
| Backend | FastAPI app booting on `:8000` with `/` and `/health` |
| Config | `pydantic-settings` Settings reading `.env` |
| DB wiring | SQLAlchemy `engine`, `SessionLocal`, `Base`, `get_db` (defined, not yet used) |
| Frontend | React+Vite app on `:5173` showing a Home page that pings the backend |
| Run scripts | `run-backend.bat`, `run-frontend.bat`, `run-all.bat` |
| Docs | Architecture docs + this sprint's docs + generated PDF |

What is **explicitly out of scope** for Sprint 0: authentication, database
tables/migrations, and any candidate/recruiter feature. Those begin in Sprint 1.

## 3. High-level picture

```
                 ┌──────────────────────────────────────────────┐
   Browser  ───► │  React + Vite  (frontend, http://localhost:5173) │
                 └───────────────┬──────────────────────────────┘
                                 │  HTTP (fetch) — JSON
                                 ▼
                 ┌──────────────────────────────────────────────┐
                 │  FastAPI  (backend, http://localhost:8000)     │
                 │    main.py  →  /  and  /health                 │
                 │    core/config.py   (settings from .env)       │
                 │    core/database.py (engine/session — ready)   │
                 └───────────────┬──────────────────────────────┘
                                 │  SQLAlchemy (wired, unused in S0)
                                 ▼
                 ┌──────────────────────────────────────────────┐
                 │  Supabase PostgreSQL  (cloud)  — connected S1  │
                 └──────────────────────────────────────────────┘
```

In Sprint 0 the **top two boxes are alive and talking**. The database box is
*wired but dormant*: the connection code exists, but nothing imports it yet, so
the server boots even without real database credentials.

## 4. Key design decisions made this sprint

1. **Monorepo** (backend + frontend + docs in one folder). Simpler to learn,
   one place to run scripts, docs sit beside the code they describe.
2. **Python 3.12 via a virtual environment**, even though the machine's global
   Python is 3.14. Reason: several packages (`psycopg2-binary`, etc.) ship
   prebuilt wheels for 3.12 but may not yet for 3.14. The `.venv` isolates us.
3. **`models/` vs `schemas/` separation** from day one (SQLAlchemy = DB shape,
   Pydantic = API shape). Empty now, but the homes exist.
4. **Layered backend** (`routers → services → models`). Folders created empty.
5. **Settings via `pydantic-settings`** so configuration is typed and validated
   in one place instead of scattered `os.getenv` calls.
6. **Optional DB URLs in Sprint 0** — `DATABASE_URL`/`DIRECT_URL` default to
   empty strings so the health-only server runs before Supabase exists. They
   become real in Phase B / Sprint 1.
7. **xhtml2pdf** for PDF generation — pure Python, no system libraries on
   Windows, so the docs pipeline "just works".

## 5. The two-URL Supabase plan (for Sprint 1)

Even though we connect later, the plan is decided now:

| Variable | Connection | Port | Used by |
|----------|------------|------|---------|
| `DATABASE_URL` | Transaction pooler | 6543 | the running FastAPI app |
| `DIRECT_URL` | Direct connection | 5432 | Alembic migrations |

The pooler is efficient for many short web requests; Alembic needs a direct
session for schema changes (DDL). See `DATABASE_ARCHITECTURE.md` for the full
explanation and the Windows IPv6 caveat.

## 6. Windows Installation & Startup (one-click scripts)

XQuesty ships four Windows batch scripts in the **project root** so a new
developer can go from a fresh clone to a running app in two double-clicks — no
memorising commands. They are plain `cmd.exe` scripts (every section is
commented) and are safe to re-run.

```
xquesty/
├── install.bat        <- one-time setup: checks + backend + frontend + migrations
├── run-backend.bat    <- start FastAPI (uvicorn) on :8000
├── run-frontend.bat   <- start Vite on :5173
└── run-all.bat        <- start BOTH in two separate windows
```

### 6.1 `install.bat` — the installer

Run it once after cloning. It is **idempotent**: re-running reuses the existing
virtual environment and only installs what is missing.

| Step | What it does | If it fails |
|------|--------------|-------------|
| 1. Python check | `python` / `py` must resolve | Clear error + python.org link, then **stops** |
| 2. Node check | `node` **and** `npm` must resolve | Clear error + nodejs.org link, then **stops** |
| 3. Backend | seeds `backend\.env` from `.env.example` (if missing) · creates `.venv` · activates it · upgrades `pip` · `pip install -r requirements.txt` · `alembic upgrade head` | Migrations failing (no DB creds yet) only **warns** and continues |
| 4. Frontend | `npm install` in `frontend\` | Stops with a clear error |
| 5. Verify | imports `fastapi/uvicorn/sqlalchemy/alembic` · checks `frontend\node_modules` exists · checks DB is at `(head)` | Reports exactly what is missing |
| 6. Done | prints **`Installation completed successfully`** | — |

A failed install jumps to a shared `:fail` banner and returns a **non-zero exit
code** so CI / chained scripts can detect it.

> **Database note.** `alembic upgrade head` needs `DATABASE_URL` / `DIRECT_URL`
> filled into `backend\.env`. On a brand-new clone those are blank, so the
> installer seeds the file, warns, and tells you to run
> `cd backend && .venv\Scripts\python.exe -m alembic upgrade head` once the
> credentials are in. All the *code* setup still completes.

![install.bat — Python/Node checks pass and setup begins](screenshots/13-install-bat-start.png)
![install.bat — "Installation completed successfully" with all verifications OK](screenshots/14-install-bat-success.png)

### 6.2 `run-backend.bat`
Moves into `backend\`, **activates `.venv`**, and starts
`uvicorn app.main:app --reload --port 8000`. Swagger UI is at
`http://localhost:8000/docs`.

### 6.3 `run-frontend.bat`
Moves into `frontend\` and runs `npm run dev` (Vite) on
`http://localhost:5173` with hot-module reloading.

### 6.4 `run-all.bat`
Uses `start "title" cmd /k ...` to open **two** console windows — one running
`run-backend.bat`, one running `run-frontend.bat` — so both servers run at once.
You can close the launcher window; the two server windows keep running.

![run-all.bat — backend and frontend running in two windows](screenshots/15-run-all-two-windows.png)

## 7. Exit criteria (when Sprint 0 is "done")

- [x] Backend boots on `http://localhost:8000`, `/health` returns `{"status":"ok"}`
- [x] Swagger UI served at `/docs`
- [x] Frontend boots on `http://localhost:5173`, shows the XQuesty Home page
- [x] `install.bat` installs everything (Python/Node checks, deps, migrations, verification)
- [x] `run-backend.bat` / `run-frontend.bat` / `run-all.bat` launch the servers
- [x] `docs/` exists with architecture + Sprint 0 docs
- [x] Sprint 0 PDF generated with backend + frontend + install/run scripts explained
- [x] Install/startup screenshots captured (install.bat start/success + run-all two windows)

See `SPRINT_REPORT.md` for the full verification log.
