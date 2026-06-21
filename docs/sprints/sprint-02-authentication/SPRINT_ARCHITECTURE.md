# Sprint 2 — Architecture (Database + Authentication)

> **Sprint goal:** Connect XQuesty to its Supabase PostgreSQL database, create
> the first real table (**users**) via Alembic, and build a complete JWT
> authentication system — backend APIs **and** frontend pages — with three
> roles (admin, recruiter, candidate).

**Out of scope (do NOT build yet):** the Candidate Module (profiles, CVs,
applications). Sprint 2 stops at "a user can register, log in, stay logged in,
hit a protected page, and log out."

> **Design source (Stitch).** The Login and Register screens are designed in
> **Google Stitch** first, then implemented in React — see
> [`STITCH_DESIGN.md`](STITCH_DESIGN.md) for prompts, generated screens, the
> component mapping, and the approved extras (Remember me, password toggle,
> Forgot-password placeholder).

---

## 1. What we are building

**Backend**
- Live Supabase PostgreSQL connection (SQLAlchemy engine using the pooler URL).
- Alembic initialised; first migration creates the `users` table.
- `User` model with role (admin / recruiter / candidate), hashed password.
- Password hashing (bcrypt) and JWT (access + refresh) utilities.
- Auth APIs: **register, login, refresh, logout, me**.

**Frontend**
- Routing (react-router) with `/`, `/login`, `/register`, `/dashboard`.
- An **Auth context** holding the user + tokens, persisted across reloads.
- Login and Register pages wired to the backend.
- A **protected route** (`/dashboard`) that redirects anonymous users to login.
- A **logout** button that clears the session.
- Landing page Get Started / Login buttons now navigate for real.

---

## 2. Decisions (recommended defaults — confirm before coding)

| Decision | Recommended | Alternative |
|----------|-------------|-------------|
| **Token storage / transport** | `localStorage` + `Authorization: Bearer` header | httpOnly secure cookies (more XSS-safe, needs CSRF handling) |
| **Logout** | Stateless: client clears tokens; `/auth/logout` returns 200 | Server-side refresh-token denylist table (true revocation) |
| **Primary key** | Integer auto-increment (`id`) | UUID (avoids enumeration) |
| **Role storage** | `String(20)` column validated by a Python `Enum` | Native Postgres `ENUM` type (trickier Alembic migrations) |
| **Password hashing** | `bcrypt` (used directly) | `passlib` (unmaintained — breaks on bcrypt 5), `pwdlib` |
| **JWT library** | `python-jose[cryptography]` | `PyJWT` |
| **Login transport** | OAuth2 form (`username`+`password`) so Swagger's Authorize works | JSON body |
| **Frontend HTTP** | `axios` (clean refresh interceptor) | native `fetch` wrapper |

These shape the code; the rest of this document assumes the **recommended**
column. Tell me to change any and I'll update the plan before writing code.

---

## 3. The authentication flow

```
REGISTER
  Browser ──POST /auth/register {email,password,role}──► FastAPI
        hash password (bcrypt) → INSERT users → 201 {id,email,role}

LOGIN
  Browser ──POST /auth/login (form: username=email, password)──► FastAPI
        verify password → issue ACCESS (short) + REFRESH (long) JWT
        ◄── {access_token, refresh_token, token_type:"bearer"}
        frontend stores both in localStorage

AUTHENTICATED REQUEST
  Browser ──GET /auth/me  Authorization: Bearer <access>──► FastAPI
        get_current_user decodes access token → loads User → 200 {user}

REFRESH (access expired)
  Browser ──POST /auth/refresh {refresh_token}──► FastAPI
        validate refresh (type=refresh) → issue new access ◄── {access_token}

LOGOUT
  Browser ──POST /auth/logout──► 200 ;  frontend deletes tokens
```

### Access vs refresh token
| | Access token | Refresh token |
|--|--------------|---------------|
| Lifetime | short (30 min) | long (7 days) |
| Sent on | every API request | only to `/auth/refresh` |
| Claim `type` | `"access"` | `"refresh"` |
| Purpose | prove identity per request | get a new access token without re-login |

Both are signed JWTs (HS256) with claims: `sub` (user id), `role`, `type`,
`iat`, `exp`. Secret is `SECRET_KEY` from `.env`.

---

## 4. Backend layered design

```
routers/auth.py        HTTP endpoints (register/login/refresh/logout/me)
      │ calls
services/auth_service.py  business logic (create user, authenticate)
      │ uses
core/security.py       hash_password, verify_password, create/verify JWT
core/deps.py           get_db, oauth2_scheme, get_current_user, role guards
      │ reads/writes
models/user.py         SQLAlchemy User table  (Base)
schemas/…              Pydantic shapes (UserCreate, UserOut, Token, …)
```

Each layer has one job: routers handle HTTP, services hold logic, security does
crypto, models are the DB, schemas validate I/O. A router never hashes a
password directly — it asks the service, which asks `security`.

---

## 5. Database: the `users` table

| Column | Type | Notes |
|--------|------|-------|
| `id` | Integer, PK | auto-increment |
| `email` | String, unique, indexed, not null | login identifier |
| `password_hash` | String, not null | bcrypt hash (never the raw password) |
| `role` | String(20), not null | one of `admin` / `recruiter` / `candidate` |
| `is_active` | Boolean, default true | soft-disable accounts |
| `created_at` | DateTime, default now | audit |
| `updated_at` | DateTime, auto-update | audit |

**Roles** are a Python `Enum` (`UserRole`) used by Pydantic for validation; the
column itself is a plain string so migrations stay simple. Role is chosen at
registration (candidate or recruiter); `admin` is created manually/seeded, not
via public register.

### Alembic
- `alembic.ini` + `alembic/env.py` configured to use **`DIRECT_URL`** (port
  5432), because migrations (DDL) must not go through the transaction pooler.
- `env.py` sets `target_metadata = Base.metadata` and imports the models so
  `--autogenerate` sees the `users` table.
- First migration: `alembic revision --autogenerate -m "create users table"`
  then `alembic upgrade head`.

---

## 6. API endpoints (Sprint 2)

| Method | Path | Auth | Body / params | Returns |
|--------|------|------|---------------|---------|
| POST | `/auth/register` | none | `{email, password, role}` | `201 UserOut` |
| POST | `/auth/login` | none | form `username`, `password` | `Token {access, refresh}` |
| POST | `/auth/refresh` | none | `{refresh_token}` | `{access_token}` |
| POST | `/auth/logout` | bearer | — | `{message}` (client clears tokens) |
| GET | `/auth/me` | bearer | — | `UserOut` |

`UserOut` never includes `password_hash`. Validation errors → 422; bad
credentials → 401; duplicate email → 409.

---

## 7. Frontend architecture

```
main.jsx
  └─ <BrowserRouter><AuthProvider><App/></AuthProvider></BrowserRouter>

App.jsx  (Routes)
  ├─ "/"          Landing            (public)
  ├─ "/login"     Login              (public)
  ├─ "/register"  Register           (public)
  └─ "/dashboard" <RequireAuth><Dashboard/></RequireAuth>   (protected)

context/AuthContext.jsx
  - state: { user, accessToken, refreshToken, loading }
  - actions: register(), login(), logout(), refresh()
  - persistence: tokens in localStorage; on load, hydrate user via /auth/me
  - exposes useAuth() hook

services/authApi.js  (axios instance)
  - baseURL = VITE_API_BASE_URL
  - request interceptor: attach Bearer access token
  - response interceptor: on 401, try /auth/refresh once, then retry
```

- **RequireAuth**: if not authenticated → `<Navigate to="/login"/>`.
- **Auth persistence**: tokens survive reload via localStorage; `AuthProvider`
  restores the session on app start.
- **Logout button**: in the Navbar/Dashboard when logged in → clears tokens,
  calls `/auth/logout`, redirects to `/`.
- Landing CTAs (`Get Started`, `Login`) switch from `console.log` to real
  `navigate("/register" | "/login")`.

---

## 7b. Frontend authentication flows (detailed)

The frontend keeps **one source of truth** — `AuthContext` — which holds the
current `user` and exposes `login`, `register`, `logout`. Tokens live in
`localStorage`; the axios instance in `authApi.js` attaches the access token to
every request and silently refreshes it on a 401.

**Register flow**
```
Register page form (email, password, role)
  → useAuth().register(email, password, role)
      → authApi.registerUser()  POST /auth/register   (201)
      → authApi.login()         POST /auth/login       (stores access+refresh)
      → authApi.getMe()         GET  /auth/me          (loads the user)
  → AuthContext.setUser(user)
  → navigate("/dashboard")
```

**Login flow**
```
Login page form (email, password)
  → useAuth().login(email, password)
      → authApi.login()  POST /auth/login  → store tokens
      → authApi.getMe()  GET  /auth/me     → user
  → setUser(user) → navigate(to the page they wanted, or "/dashboard")
```

**Protected route flow**
```
<Route path="/dashboard" element={<RequireAuth><Dashboard/></RequireAuth>} />
RequireAuth reads useAuth():
  loading?         → show "Loading..." (session still being restored)
  isAuthenticated? → render the page
  else             → <Navigate to="/login" replace />   (guests bounced)
```

**Refresh token flow (automatic, invisible to pages)**
```
Any api request returns 401
  → axios response interceptor (authApi.js)
      → POST /auth/refresh { refresh_token }   → new access token
      → store it, retry the original request once
  → if refresh also fails → clear tokens → next guarded nav goes to /login
```

**Logout flow**
```
Logout button → useAuth().logout()
  → authApi.logout()  POST /auth/logout  (best-effort) → clear localStorage
  → setUser(null) → navigate("/")
```

**Session restore flow (on app load / page refresh)**
```
AuthProvider mounts → if a token exists in localStorage:
  → authApi.getMe()   (interceptor refreshes the access token if expired)
  → success → setUser(user)   (you stay logged in across refreshes)
  → failure → clear tokens
→ set loading=false  (RequireAuth waits for this before deciding)
```

## 8. Security notes (taught, not skipped)
- Passwords are **never** stored or logged in plaintext — only bcrypt hashes.
- `SECRET_KEY` must be a strong random value in `.env` (generate with
  `python -c "import secrets; print(secrets.token_hex(32))"`), never committed.
- `localStorage` tokens are simple but XSS-exposed; documented trade-off vs
  httpOnly cookies.
- Stateless logout means a stolen access token is valid until it expires (30
  min) — the denylist alternative is noted for a future hardening sprint.

---

## 9. Prerequisites from you
- A Supabase project with the `users`-less database ready.
- `backend/.env` filled with `DATABASE_URL` (pooler `:6543`), `DIRECT_URL`
  (direct `:5432`), and a strong `SECRET_KEY`. Implementation can't run
  migrations or auth without these.

---

## 10. Exit criteria
- [ ] Live Supabase connection verified (prints server version)
- [ ] Alembic migration creates `users`
- [ ] register / login / refresh / logout / me all work (tested in Swagger)
- [ ] Passwords stored hashed; `UserOut` never leaks the hash
- [ ] Frontend register + login pages work end-to-end
- [ ] `/dashboard` is protected; anonymous users are redirected to `/login`
- [ ] Session persists across reload; logout clears it
- [ ] Sprint 2 docs + PDF with screenshots
