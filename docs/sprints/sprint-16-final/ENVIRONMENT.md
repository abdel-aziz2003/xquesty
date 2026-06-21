# XQuesty — Environment Guide

## Backend (`backend/.env`)
| Var | Purpose |
|-----|---------|
| `DATABASE_URL` | Runtime DB connection — Supabase **pooler** URL (port 6543). Used by the app. |
| `DIRECT_URL` | Direct DB connection (port 5432) — used by **Alembic** migrations. |
| `SECRET_KEY` | JWT signing secret (use a long random value in production). |
| `FRONTEND_ORIGIN` | Allowed CORS origin (default `http://localhost:5173`). |
| `APP_NAME`, `APP_ENV` | Display name / environment label. |

> **Supabase gotcha:** the app uses the **pooler** URL (`DATABASE_URL`), while
> Alembic uses the **direct** URL (`DIRECT_URL`). Keep both set. (Transient
> "could not translate host name … pooler.supabase.com" errors are network blips;
> `pool_pre_ping=True` reconnects — just retry.)

## Frontend (`frontend/.env` — optional)
| Var | Purpose |
|-----|---------|
| `VITE_API_BASE_URL` | Backend base URL (default `http://localhost:8000`). Set to your API origin in production. |

## Secrets handling
- Never commit `.env`. Rotate `SECRET_KEY` on deploy; invalidates existing tokens.
- Use the platform's secret store (e.g. Render/Fly/Railway/Vercel env vars).
