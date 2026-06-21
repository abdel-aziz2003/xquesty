# Sprint 0 — Report

**Sprint:** 0 — Foundation & Project Setup
**Status:** Complete (foundation). Supabase live-connection deferred to Sprint 1.
**Environment:** Windows 11 · Python 3.12.10 (venv) · Node 24 · npm 11

---

## 1. Summary

Sprint 0 produced a runnable two-part application skeleton plus full
documentation. The backend (FastAPI) boots on port 8000 and answers health
checks; the frontend (React+Vite) boots on port 5173 and displays the XQuesty
landing page while pinging the backend. Three `.bat` scripts give one-click
startup. No business features, no database tables, no auth — by design.

---

## 2. Backend implementation

### File: `backend/app/main.py`
**Purpose:** The application entry point that uvicorn loads.
**Why it exists:** Something must create the `FastAPI()` object, register
middleware, and expose endpoints.
**Dependencies:** `fastapi`, `fastapi.middleware.cors`, `app.core.config.settings`.
**Used by:** uvicorn (`uvicorn app.main:app`).
**Key sections:**
- Creates `app = FastAPI(title, version, description)` → drives the `/docs` page.
- Adds `CORSMiddleware` allowing `settings.FRONTEND_ORIGIN` (5173) so the
  browser permits cross-origin calls from React to the API.
- `GET /` returns app/status/env; `GET /health` returns `{"status":"ok"}`.
**How to test:** `uvicorn app.main:app --reload --port 8000`, then open
`http://localhost:8000/health`.

### File: `backend/app/core/config.py`
**Purpose:** One typed `Settings` class, loaded from `.env`.
**Why it exists:** Centralizes configuration; validates and type-converts env
vars; fails fast on bad config.
**Dependencies:** `pydantic-settings`.
**Used by:** `database.py`, `main.py` (and `security.py` in Sprint 1).
**Key sections:**
- `model_config = SettingsConfigDict(env_file=".env", extra="ignore")`.
- `DATABASE_URL`/`DIRECT_URL` default to `""` so Sprint 0 boots without a DB.
- `@lru_cache get_settings()` parses `.env` once; `settings` is the singleton.

### File: `backend/app/core/database.py`
**Purpose:** The single DB access point.
**Why it exists:** Connection logic must live in one place for every model and
endpoint to reuse.
**Dependencies:** `sqlalchemy`, `app.core.config.settings`.
**Used by:** future models (`Base`) and DB endpoints (`get_db`). *Not imported
anywhere in Sprint 0*, which is why the empty `DATABASE_URL` causes no error.
**Key sections:**
- `engine = create_engine(DATABASE_URL, pool_pre_ping=True)` — checks a
  connection is alive before use (poolers drop idle ones).
- `SessionLocal` — session factory (one session ≈ one request).
- `Base` — parent class for all ORM models.
- `get_db()` — `yield` the session, `finally: close()` so it never leaks.

### File: `backend/requirements.txt`
The Sprint 0 dependency set: `fastapi`, `uvicorn[standard]`, `SQLAlchemy`,
`alembic`, `psycopg2-binary`, `pydantic`, `pydantic-settings`. Auth packages
are intentionally deferred to Sprint 1.

### File: `backend/.env.example`
Template documenting the **two-URL Supabase pattern** and the `SECRET_KEY`
generation command. The real `.env` is gitignored.

### Package markers: `app/__init__.py` (×7)
Empty files that make each folder an importable Python package, enabling
`from app.core.config import settings`.

---

## 3. Frontend implementation

### File: `frontend/src/pages/Home.jsx`
**Purpose:** The landing page; proves the frontend runs and can reach the API.
**Dependencies:** React (`useState`, `useEffect`), `../services/api`.
**Used by:** `App.jsx`.
**Key sections:** `useEffect(..., [])` runs once after first render and calls
`getApiHealth()`; the result updates `backendStatus` state and re-renders.

### File: `frontend/src/services/api.js`
**Purpose:** The one place that knows the backend base URL and how to call it.
**Key sections:** reads `import.meta.env.VITE_API_BASE_URL` (falls back to
`http://localhost:8000`); `getApiHealth()` fetches `/health` and returns JSON.

### File: `frontend/src/App.jsx`
**Purpose:** Root component; renders `<Home/>`. Later holds the router.

### Files: `frontend/src/App.css`, `index.css`
Page styles and global reset. Replaced Vite's demo styles.

### File: `frontend/.env.example`
`VITE_API_BASE_URL=http://localhost:8000`. Teaches Vite's `VITE_` prefix rule.

### File: `frontend/index.html`
HTML shell; title changed to **XQuesty**; loads `/src/main.jsx`.

---

## 4. Run scripts

| File | What it does |
|------|--------------|
| `run-backend.bat` | `cd` to `backend`, activate `.venv`, run `uvicorn app.main:app --reload --port 8000` |
| `run-frontend.bat` | `cd` to `frontend`, run `npm run dev` |
| `run-all.bat` | `start` two titled windows, each running one of the above |

All three use `%~dp0` (the script's own folder) so they work regardless of the
working directory and despite the space in `xquesty project`. Every line is
commented inside the files.

---

## 5. API endpoints (Sprint 0)

| Method | Path | Tag | Purpose | Example response |
|--------|------|-----|---------|------------------|
| GET | `/` | Health | Landing/info | `{"app":"XQuesty API","status":"running","env":"development"}` |
| GET | `/health` | Health | Health check | `{"status":"ok"}` |
| GET | `/docs` | — | Swagger UI (auto) | HTML page |
| GET | `/openapi.json` | — | OpenAPI schema (auto) | JSON |

---

## 6. Database changes

**None.** No tables, no migrations. The SQLAlchemy `engine`/`Base`/`get_db`
are defined but unused. Database work starts in Sprint 1.

---

## 7. How to test (full manual run)

```powershell
# Option A — one click
.\run-all.bat
# Two windows open. Then visit:
#   http://localhost:8000/health   -> {"status":"ok"}
#   http://localhost:8000/docs     -> Swagger UI
#   http://localhost:5173          -> XQuesty page, "Backend status: online"

# Option B — manual
cd backend
.\.venv\Scripts\Activate.ps1
uvicorn app.main:app --reload --port 8000
# new terminal:
cd frontend
npm run dev
```

**Automated checks performed during the build:**
- `GET /health` → `{"status":"ok"}` ✅
- `GET /` → `{"app":"XQuesty API",...}` ✅
- `run-backend.bat` served `/health` ✅
- `run-frontend.bat` served HTTP 200 containing "XQuesty" ✅

---

## 8. Problems encountered & fixes

| # | Problem | Cause | Fix |
|---|---------|-------|-----|
| 1 | Global Python is 3.14 (bleeding edge) | Risk of missing wheels for psycopg2 etc. | Created the venv with `py -3.12`; psycopg2-binary `cp312` wheel installed cleanly |
| 2 | Backend refused to boot (missing DB URLs) | `DATABASE_URL`/`DIRECT_URL` were required | Gave them empty-string defaults so the health-only server boots; real values come in Sprint 1 |
| 3 | `TestClient` import failed | New Starlette wants `httpx` for the test client | Skipped TestClient; verified over real HTTP by booting uvicorn and requesting `/health` |
| 4 | `Invoke-WebRequest /docs` errored | Non-interactive PowerShell needs `-UseBasicParsing` | Used `-UseBasicParsing`; `/docs` confirmed working |
| 5 | Screenshot capture aborted: "port 8000/5173 in use" | Orphaned `uvicorn --reload` supervisor+worker kept the port after their `cmd` window was closed | Killed the orphaned PIDs with `taskkill /F /T`; the script now refuses to run if a port is busy, avoiding collisions |

---

## 9. Verification checklist

- [x] Project structure created exactly as designed
- [x] Backend dependencies installed on Python 3.12
- [x] Backend boots on `http://localhost:8000`
- [x] `GET /health` returns `{"status":"ok"}`
- [x] Swagger UI available at `/docs`
- [x] Frontend dependencies installed
- [x] Frontend boots on `http://localhost:5173` showing XQuesty
- [x] `run-backend.bat` verified
- [x] `run-frontend.bat` verified
- [x] `run-all.bat` created (opens both windows)
- [x] Architecture docs written (5)
- [x] Sprint 0 docs written (4)
- [x] Sprint 0 PDF generated
- [x] Screenshots captured automatically (Pillow + Playwright) and embedded in the PDF
- [ ] Supabase live connection (Sprint 1)

---

## 10. Screenshots

These are generated **automatically** — no manual snipping. Run:

```powershell
backend\.venv\Scripts\python.exe docs\tools\capture_screenshots.py
backend\.venv\Scripts\python.exe docs\tools\build_pdf.py 0
```

`capture_screenshots.py` renders the terminal images with Pillow and the
browser images with Playwright (Chromium), starting/stopping the servers
itself. Any image still missing shows a `[SCREENSHOT PENDING]` box in the PDF.
See `docs/architecture/SCREENSHOT_AUTOMATION.md` for how it works.

### Screenshot 01 — Project structure
![Project structure](screenshots/01-project-structure.png)

### Screenshot 02 — Virtual environment created (Python 3.12.10)
![Venv created](screenshots/02-venv-created.png)

### Screenshot 03 — Backend dependencies installed
![Backend deps](screenshots/03-backend-deps-installed.png)

### Screenshot 04 — Backend /health working
![Backend health](screenshots/04-backend-health.png)

### Screenshot 05 — Swagger /docs page
![Swagger docs](screenshots/05-swagger-docs.png)

### Screenshot 06 — Frontend Home page in browser
![Frontend home](screenshots/06-frontend-home.png)

### Screenshot 07 — run-all.bat: backend + frontend windows running
![run-all working](screenshots/07-run-all-working.png)
