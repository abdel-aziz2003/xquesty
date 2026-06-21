# Sprint 2 — Implementation Plan (Database + Authentication)

Ordered steps. Backend first (so the APIs exist), then frontend (which consumes
them). Nothing is coded until you approve this plan and the decisions in
`SPRINT_ARCHITECTURE.md` §2.

---

## Phase 0 — Prerequisites (you)

### STEP 0 — Fill `backend/.env`
```
DATABASE_URL=postgresql://postgres.<ref>:<pwd>@aws-0-<region>.pooler.supabase.com:6543/postgres
DIRECT_URL=postgresql://postgres:<pwd>@db.<ref>.supabase.co:5432/postgres
SECRET_KEY=<python -c "import secrets; print(secrets.token_hex(32))">
```
Without these, migrations and auth cannot run.

---

## Phase A — Database connection & dependencies

### STEP 1 — Add backend dependencies
`requirements.txt` += `python-jose[cryptography]`, `bcrypt`,
`python-multipart`, `email-validator`; then
`backend\.venv\Scripts\python.exe -m pip install -r requirements.txt`.

### STEP 2 — Verify the live Supabase connection
Small script: `create_engine(DATABASE_URL)` → `SELECT version()` → print it.
**Verify:** Postgres version prints. (Screenshot: db connection working.)

---

## Phase B — Alembic & the users table

### STEP 3 — Initialise Alembic
Create `alembic.ini`, `alembic/env.py` (using `DIRECT_URL` and
`Base.metadata`), `alembic/script.py.mako`.

### STEP 4 — User model
Create `app/models/user.py` — `UserRole` enum (admin/recruiter/candidate) and
the `User` table (id, email unique, password_hash, role, is_active, timestamps).
Import it so Alembic sees it.

### STEP 5 — First migration
```powershell
cd backend
.\.venv\Scripts\alembic.exe revision --autogenerate -m "create users table"
.\.venv\Scripts\alembic.exe upgrade head
```
**Verify:** `users` table appears in Supabase. (Screenshot: migration + table.)

---

## Phase C — Security & schemas

### STEP 6 — Security utilities
`app/core/security.py`: `hash_password`, `verify_password` (bcrypt directly);
`create_access_token`, `create_refresh_token`, `decode_token` (python-jose).

### STEP 7 — Pydantic schemas
`app/schemas/user.py` (`UserCreate`, `UserOut`), `app/schemas/token.py`
(`Token`, `TokenPayload`, `RefreshRequest`).

### STEP 8 — Dependencies
`app/core/deps.py`: `oauth2_scheme`, `get_current_user` (decode access token,
load user), and `require_role(...)` guard for later sprints.

---

## Phase D — Auth service & routes

### STEP 9 — Auth service
`app/services/auth_service.py`: `register_user` (reject duplicate email, hash
password, insert), `authenticate_user` (lookup + verify password).

### STEP 10 — Auth router
`app/routers/auth.py`: `POST /auth/register`, `POST /auth/login`
(OAuth2 form), `POST /auth/refresh`, `POST /auth/logout`, `GET /auth/me`.
Wire it in `main.py` (`app.include_router(auth.router)`).

### STEP 11 — Test the API in Swagger
Register → Login (use Authorize) → /auth/me → /auth/refresh → /auth/logout.
**Verify + screenshots:** each endpoint returns the expected result.

---

## Phase E — Frontend auth

### STEP 12 — Frontend dependencies
`cd frontend; npm install react-router-dom axios`.

### STEP 13 — API client + Auth context
`src/services/authApi.js` (axios instance, Bearer interceptor, refresh-on-401);
`src/context/AuthContext.jsx` (state, login/register/logout, localStorage
persistence, `useAuth()`).

### STEP 14 — Routing shell
Edit `main.jsx` (wrap in `BrowserRouter` + `AuthProvider`) and `App.jsx`
(`<Routes>`: `/`, `/login`, `/register`, `/dashboard`).

### STEP 15 — Pages
`src/pages/Login.jsx`, `src/pages/Register.jsx` (role select),
`src/pages/Dashboard.jsx` (protected; shows user + logout button).

### STEP 16 — Protected route + real nav
`src/components/RequireAuth.jsx`; update landing `Navbar/Hero/Pricing/CTA`
buttons to `navigate("/register" | "/login")`; show Logout when authenticated.

### STEP 17 — End-to-end test
Register in the UI → redirected/logged in → reload (session persists) → visit
`/dashboard` → logout → `/dashboard` now redirects to `/login`.
**Verify + screenshots:** register page, login page, dashboard, protected
redirect.

---

## Phase F — Docs & PDF

### STEP 18 — Sprint 2 report + screenshots + PDF
Write `SPRINT_REPORT.md`; add a Sprint 2 capture script (backend + frontend
running) for the auth screenshots; `build_pdf.py 2`.

---

## Screenshots planned
`01-db-connection`, `02-users-migration`, `03-register-api-swagger`,
`04-login-api-swagger`, `05-me-api-swagger`, `06-register-page`,
`07-login-page`, `08-dashboard-protected`, `09-logout-and-redirect`.

## Confirmed NOT in this sprint
- ❌ Candidate Module (profiles, CV upload, applications)
- ❌ Recruiter/company/job features
- ❌ Email verification / password reset (future hardening)
