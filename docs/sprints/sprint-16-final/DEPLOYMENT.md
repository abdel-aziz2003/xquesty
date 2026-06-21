# XQuesty — Deployment Guide

## Overview
Two deployables: a **FastAPI** backend (Python 3.12) and a **static** React build
(Vite). Database is **Supabase PostgreSQL**.

## 1. Backend
```
cd backend
python -m venv .venv && .venv\Scripts\pip install -r requirements.txt
# set env (see ENVIRONMENT.md): DATABASE_URL, DIRECT_URL, SECRET_KEY, FRONTEND_ORIGIN
.venv\Scripts\python.exe -m alembic upgrade head        # migrate (uses DIRECT_URL)
.venv\Scripts\python.exe seed_admin.py                  # seed an admin (optional)
# production server (pick one):
.venv\Scripts\python.exe -m uvicorn app.main:app --host 0.0.0.0 --port 8000
#   or: gunicorn -k uvicorn.workers.UvicornWorker app.main:app -w 4 -b 0.0.0.0:8000
```
- Health: `GET /health` → `{"status":"ok"}` (use as the platform health check).
- Static uploads are served at `/files` from `backend/uploads/`. For production,
  prefer object storage (S3/Supabase Storage) + signed URLs; mount a persistent
  volume if keeping local files.

## 2. Frontend
```
cd frontend
npm ci
# set VITE_API_BASE_URL to the deployed API origin
npm run build           # outputs frontend/dist/  (static)
```
Serve `frontend/dist/` from any static host/CDN (Vercel/Netlify/Nginx). SPA
fallback: route unknown paths to `index.html` (client-side routing).

## 3. CORS & origins
Set backend `FRONTEND_ORIGIN` to the deployed frontend URL; set frontend
`VITE_API_BASE_URL` to the deployed API URL. The public job page
(`/public/jobs/{slug}`) needs no auth and works cross-origin via the same CORS.

## 4. Reverse proxy (recommended)
Terminate TLS at a proxy (Nginx/Caddy); forward `/` → static frontend and
`/api`-style paths or a subdomain (`api.xquesty.com`) → uvicorn. Add security
headers (HSTS, X-Content-Type-Options, etc.) at the proxy.

## 5. Pre-deploy checklist
- [ ] `alembic upgrade head` on the target DB (single head `6e3bd8c7df68`)
- [ ] env vars set (ENVIRONMENT.md); strong `SECRET_KEY`
- [ ] `npm run build` artifact deployed; `VITE_API_BASE_URL` correct
- [ ] CORS origin matches the deployed frontend
- [ ] admin seeded; smoke-test `/health`, `/docs`, login, a public job link
- [ ] (recommended) rate limiting on auth + public endpoints; object storage for CVs
```
