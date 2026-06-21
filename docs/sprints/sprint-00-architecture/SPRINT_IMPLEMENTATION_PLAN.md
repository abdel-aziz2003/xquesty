# Sprint 0 — Implementation Plan

The exact, ordered steps used to build the foundation. Each step lists the
action, the command(s), and how it was verified. (This is the plan *as
executed*, so it doubles as a reproducible build recipe.)

---

## Phase A — Backend foundation

### STEP 1 — Create the folder structure
**Action:** Create all directories + Python package markers.
```powershell
# directories
backend/app/{core,models,schemas,routers,services,utils}
backend/alembic/versions
docs/{architecture,tools,sprints/sprint-00/screenshots}
# package markers
backend/app/__init__.py  (and one in each app subpackage)
```
**Verify:** the tree prints exactly as in `SPRINT_FOLDER_STRUCTURE.md`.

### STEP 2 — Root config files
**Action:** Create `.gitignore`, `README.md`.
**Why:** Protect secrets from git; document the project entry point.

### STEP 3 — Backend dependency + env templates
**Action:** Create `backend/requirements.txt` and `backend/.env.example`.
**Key teaching:** the **two-URL Supabase pattern** is documented in
`.env.example` (pooler `:6543` for the app, direct `:5432` for Alembic).

### STEP 4 — Backend code
**Action:** Create `app/core/config.py`, `app/core/database.py`, `app/main.py`.
- `config.py` — typed Settings from `.env` (DB URLs default to empty so the
  health-only server boots without Supabase).
- `database.py` — `engine`, `SessionLocal`, `Base`, `get_db()`.
- `main.py` — FastAPI app, CORS, `GET /` and `GET /health`.

### STEP 5 — Virtual environment (Python 3.12)
```powershell
py -3.12 -m venv "backend/.venv"
backend/.venv/Scripts/python.exe --version      # -> Python 3.12.10
```

### STEP 6 — Install backend dependencies
```powershell
backend/.venv/Scripts/python.exe -m pip install -r backend/requirements.txt
```
**Result:** fastapi 0.137, uvicorn 0.49, SQLAlchemy 2.0.51, alembic 1.18,
psycopg2-binary 2.9.12, pydantic 2.13, pydantic-settings 2.14 installed.

### STEP 7 — Verify backend boots
```powershell
# from backend/, venv active:
uvicorn app.main:app --reload --port 8000
# GET http://localhost:8000/health  -> {"status":"ok"}
# GET http://localhost:8000/        -> {"app":"XQuesty API","status":"running","env":"development"}
```

---

## Phase C — Frontend (React + Vite)

### STEP 8 — Scaffold Vite React app
```powershell
npx --yes create-vite@latest frontend --template react
```

### STEP 9 — Clean structure + XQuesty Home page
**Action:** Create `src/pages/Home.jsx`, `src/services/api.js`; rewrite
`App.jsx`, `App.css`, `index.css`; add `frontend/.env.example`; set the
`index.html` title to "XQuesty".

### STEP 10 — Install frontend dependencies
```powershell
cd frontend
npm install        # 135 packages, 0 vulnerabilities
```

### STEP 11 — Verify frontend boots
```powershell
npm run dev        # http://localhost:5173 — page shows "XQuesty"
```

---

## Phase B-prep — Run scripts

### STEP 12 — Create one-click scripts
**Action:** Create `run-backend.bat`, `run-frontend.bat`, `run-all.bat` at the
project root. They use `%~dp0` so they work despite the space in the path.
**Verify:** running each `.bat` headlessly served `/health` (backend) and HTTP
200 with "XQuesty" in the page (frontend).

---

## Phase D — Documentation + PDF

### STEP 13 — Architecture docs
Create the 5 docs under `docs/architecture/`.

### STEP 14 — Sprint 0 docs
Create the 4 docs under `docs/sprints/sprint-00/` (this file is one of them).

### STEP 15 — PDF generator + build
```powershell
# install the PDF toolchain once:
backend/.venv/Scripts/python.exe -m pip install xhtml2pdf markdown
# generate:
python docs/tools/build_pdf.py 0   # -> docs/sprints/sprint-00/sprint-00.pdf
```

### STEP 16 — Automated screenshot system
**Action:** Create `docs/tools/capture_screenshots.py` (Pillow for terminal
images, Playwright/Chromium for browser images) and update `build_pdf.py` to
embed images when present / show placeholders when missing.
```powershell
# install once:
backend/.venv/Scripts/python.exe -m pip install playwright pillow
backend/.venv/Scripts/python.exe -m playwright install chromium
# generate all 7 screenshots, then rebuild the PDF:
backend/.venv/Scripts/python.exe docs/tools/capture_screenshots.py
backend/.venv/Scripts/python.exe docs/tools/build_pdf.py 0
```
See `docs/architecture/SCREENSHOT_AUTOMATION.md` for the full explanation.

---

## Deferred to Phase B / Sprint 1 (NOT in Sprint 0)
- Create the Supabase project and fill real `DATABASE_URL` / `DIRECT_URL`.
- Live database connection test.
- Alembic initialization and the first migration.
- Authentication (register/login, JWT).
