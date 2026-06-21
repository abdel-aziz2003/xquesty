# Sprint 16 — Implementation Plan (the 9 final tasks)

1. **Full backend test suite** — ran all 13 `backend/check_*.py` suites against a
   live server → **225 passed, 0 failed**.
2. **Frontend build verification** — `npm run build` succeeds (442 kB / 122 kB
   gzip); `npm run lint` clean (silenced two intentional DX-only rules).
3. **API documentation check** — `/docs` (Swagger) exposes **43 paths**; OpenAPI
   generates without error.
4. **Database migration check** — `alembic heads` = `alembic current` =
   `6e3bd8c7df68` (single head, no divergence); 11 migrations.
5. **Security review** — see `SPRINT_REPORT.md` §security (JWT, role guards,
   ownership checks, admin seeding, sanitized public view, hashed passwords).
6. **Environment guide** — `ENVIRONMENT.md` (env vars, Supabase URLs, secrets).
7. **Deployment preparation** — `DEPLOYMENT.md` (build/run, migrations, static,
   CORS, reverse proxy notes).
8. **Final README** — this folder's README + repo run instructions below.
9. **Final architecture PDF + project report** — `sprint-16-final.pdf`
   (architecture, tables, endpoints, test results, verification).

## How to run the whole project (dev)
```
# Backend (FastAPI)
cd backend
.venv\Scripts\python.exe -m alembic upgrade head        # apply migrations
.venv\Scripts\python.exe seed_admin.py                  # seed an admin (optional)
.venv\Scripts\python.exe -m uvicorn app.main:app --port 8000   # http://localhost:8000  (/docs)

# Frontend (Vite/React)
cd frontend
npm install
npm run dev                                             # http://localhost:5173
```
Backend CORS allows `FRONTEND_ORIGIN` (default `http://localhost:5173`). The
frontend's API base is `VITE_API_BASE_URL` (default `http://localhost:8000`).

## Re-run verification
```
# all backend suites (server must be running)
for f in backend/check_*.py; do backend\.venv\Scripts\python.exe "$f" http://127.0.0.1:8000; done
# rebuild all sprint PDFs
backend\.venv\Scripts\python.exe docs\tools\build_pdf.py all
```
