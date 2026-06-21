# Sprint 2 — Report (Authentication)

> **Status:** Complete and verified. Backend on **Supabase PostgreSQL**, custom
> JWT auth, and a working React auth UI (landing → register/login → protected
> dashboard → logout).
>
> This report was regenerated after fixing three review issues:
> **(1)** database source-of-truth confusion, **(2)** non-working landing
> buttons, **(3)** the Sprint 2 PDF. See §7 (Problems & fixes).
>
> **Stitch retrofit (2026-06-20, Phase B) — fuller rebuild.** The auth screens
> were brought through the permanent **Stitch-first** workflow: Login + Register
> designs were generated in Google Stitch and approved (see
> [`STITCH_DESIGN.md`](STITCH_DESIGN.md)), then the cards were **restyled to match
> the Stitch design** — centered logo/header, **leading-icon inputs** (mail / lock
> / user) on a light fill, a bold `py-4` violet button with an arrow, and a padded
> `p-10/12` card on the `#f5f3ff` background. Approved **extras** were implemented:
> a functional **"Remember me"** (localStorage vs sessionStorage token
> persistence), a **password show/hide toggle**, and a **"Forgot password?"** link
> to a new honest `/forgot-password` placeholder page. Social login was
> intentionally omitted (needs OAuth backend). All 12 integration checks pass.

---

## 1. Database architecture (corrected)

**The application uses Supabase PostgreSQL — the single source of truth. SQLite
is NOT used as the application database.**

| Question | Answer |
|---|---|
| Which DB does the **running FastAPI app** use? | **Supabase PostgreSQL** (transaction pooler, port `6543`) via `settings.DATABASE_URL`. |
| Which DB does **Alembic** use? | **Supabase PostgreSQL** (direct/session connection, port `5432`) via `settings.DIRECT_URL`. |
| Which DB does **`run-all.bat`** use? | The same FastAPI app → **Supabase PostgreSQL**. |
| Is SQLite the main database? | **No.** It is only permitted as an optional in-memory engine for *isolated unit tests*. The running app never reads/writes SQLite. |
| Is there any SQLite file in the app path? | **No.** `grep -i sqlite backend/` returns nothing. |

**How the engine is created** (`app/core/database.py`):

```python
from sqlalchemy import create_engine
from app.core.config import settings

engine = create_engine(
    settings.DATABASE_URL,   # Supabase pooler (:6543)
    pool_pre_ping=True,
    future=True,
)
```

**The two connection strings** (`app/core/config.py` → read from `backend/.env`):

```python
DATABASE_URL: str = ""   # app  -> Supabase transaction pooler  (:6543)
DIRECT_URL:   str = ""   # alembic -> Supabase direct/session   (:5432)
```

```
# backend/.env  (values present locally; secrets not shown here)
DATABASE_URL=postgresql://postgres.<ref>:<password>@aws-1-eu-central-1.pooler.supabase.com:6543/postgres
DIRECT_URL =postgresql://postgres.<ref>:<password>@aws-1-eu-central-1.pooler.supabase.com:5432/postgres
```

**Connectivity proof** — `backend/.venv/Scripts/python.exe check_db.py`:

```
Checking Supabase connections...

[ OK ] DATABASE_URL (pooler :6543, app): PostgreSQL 17.6 on aarch64-unknown-linux-gnu
[ OK ] DIRECT_URL  (direct :5432, alembic): PostgreSQL 17.6 on aarch64-unknown-linux-gnu

All good. The app and Alembic can both reach the database.
```

> The earlier "FastAPI + SQLAlchemy + SQLite" wording came from a **separate
> scratch copy** of the project and was incorrect for this codebase. All docs
> (`DATABASE_ARCHITECTURE.md`, this report) now state the truth: Supabase
> PostgreSQL is the application database.

### `users` table (created by Alembic migration `adedd0d2c7e9`)

| Column | Type | Notes |
|---|---|---|
| `id` | INTEGER PK, indexed | auto-increment |
| `email` | VARCHAR(255) UNIQUE, indexed | login identifier |
| `password_hash` | VARCHAR(255) | bcrypt hash — never the raw password |
| `role` | VARCHAR(20) | `admin` / `recruiter` / `candidate` (default `candidate`) |
| `is_active` | BOOLEAN | soft-disable without deleting |
| `created_at` | TIMESTAMPTZ | server default `now()` |
| `updated_at` | TIMESTAMPTZ | server default `now()`, on update `now()` |

---

## 2. Backend files (current)

| File | Responsibility |
|---|---|
| `app/core/config.py` | Typed settings from `backend/.env`: `DATABASE_URL`, `DIRECT_URL`, `SECRET_KEY`, token lifetimes, `FRONTEND_ORIGIN` (`http://localhost:5173`). |
| `app/core/database.py` | SQLAlchemy `engine` (Supabase), `SessionLocal`, `Base`, `get_db()`. |
| `app/core/security.py` | bcrypt password hashing + JWT create/verify (access + refresh). |
| `app/core/deps.py` | `get_current_user` dependency — verifies the access token, loads the user. |
| `app/models/user.py` | `User` ORM model + `UserRole` enum. |
| `app/schemas/user.py` | `UserCreate`, `UserOut` (Pydantic). |
| `app/schemas/token.py` | `Token`, `AccessToken`, `RefreshRequest`. |
| `app/services/auth_service.py` | `register_user`, `authenticate_user` (business rules, e.g. duplicate-email 409). |
| `app/routers/auth.py` | `/auth/register`, `/auth/login`, `/auth/refresh`, `/auth/logout`, `/auth/me`. |
| `alembic/env.py` + `versions/adedd0d2c7e9_create_users_table.py` | Migrations against `DIRECT_URL`; creates the `users` table. |
| `check_db.py` | Verifies both Supabase connections. |

---

## 3. Frontend files (current)

| File | Responsibility |
|---|---|
| `src/main.jsx` | `BrowserRouter` → `AuthProvider` → `App`. |
| `src/App.jsx` | Routes: `/` Landing, `/login`, `/register`, `/dashboard` (guarded). |
| `src/context/AuthContext.jsx` | Global auth state; `login`, `register`, `logout`, session restore via `/auth/me`. |
| `src/services/authApi.js` | Axios instance + token store; `registerUser`, `login`, `logout`, `refresh`, `getMe`; auto-refresh on 401. |
| `src/components/RequireAuth.jsx` | Route guard → redirects guests to `/login`. |
| `src/pages/Login.jsx` / `Register.jsx` | Auth forms (already used `<Link>` routing). |
| `src/pages/Dashboard.jsx` | Protected page: shows email + role + Logout. |
| `src/pages/Landing.jsx` | Composes the landing sections. |
| `src/components/landing/Navbar.jsx`, `Hero.jsx`, `PricingSection.jsx`, `CTASection.jsx` | **Fixed in Sprint 2** — CTAs now navigate via React Router (see §7). |

---

## 4. Authentication flow

```
Register:  Register form -> AuthContext.register -> POST /auth/register
           -> auto POST /auth/login -> store {access, refresh} in localStorage
           -> GET /auth/me -> setUser -> navigate /dashboard

Login:     Login form -> POST /auth/login (OAuth2 form: username=email)
           -> store tokens -> GET /auth/me -> setUser -> navigate /dashboard

Protected: <RequireAuth> reads useAuth(); guest -> redirect /login (remember target)

Refresh:   any 401 -> axios interceptor POST /auth/refresh (refresh_token)
           -> new access token -> retry original request once

Logout:    Dashboard "Log out" -> POST /auth/logout -> clear tokens -> navigate /
```

JWTs are HS256, signed with `SECRET_KEY`. Access tokens are short-lived; refresh
tokens (7 days) mint new access tokens. The backend verifies every protected
request in `get_current_user`.

---

## 5. Landing-page button fix (Issue 2)

**What was broken:** the landing CTAs called a placeholder
`const go = (target) => console.log("navigate -> " + target)` — they only logged
to the console and never navigated. (The original comment even said *"real
routing arrives with auth in Sprint 2."*)

**The fix:** in `Navbar.jsx`, `Hero.jsx`, `PricingSection.jsx`, and
`CTASection.jsx`, `go` now uses React Router:

```jsx
import { useNavigate } from "react-router-dom";
const navigate = useNavigate();
const go = (target) => navigate(target);   // "/register" or "/login"
```

**How routing works now:** `main.jsx` wraps the app in `<BrowserRouter>`, so
`useNavigate()` is available in every component. `App.jsx` maps `/register` →
`Register` and `/login` → `Login`. Clicking a CTA performs a client-side
navigation (no full page reload). Get Started → `/register`, Login → `/login`,
every plan CTA → `/register`.

---

## 6. Screenshots (proof)

![Landing page with working Login / Get Started buttons](screenshots/01-landing-top.png)

![Register page opened by clicking "Get Started"](screenshots/02-register-page.png)

![Login page opened by clicking "Login"](screenshots/03-login-page.png)

![Authenticated dashboard showing email + role + Logout](screenshots/04-dashboard-authenticated.png)

![Guest visiting /dashboard is redirected to /login](screenshots/05-protected-route-redirect.png)

![Forgot-password placeholder page (honest "coming soon")](screenshots/06-forgot-password-page.png)

**Stitch designs (source):**

![Stitch login design](screenshots/stitch-login.png)

![Stitch register design](screenshots/stitch-register.png)

---

## 7. Problems & fixes

| # | Problem | Root cause | Fix |
|---|---|---|---|
| 1 | A report said "SQLite is the main DB". | The statement came from a separate scratch copy of the project, not this codebase. This app always used Supabase Postgres. | Corrected `DATABASE_ARCHITECTURE.md` and wrote this report stating Supabase is the source of truth; verified live with `check_db.py` (both URLs `[ OK ]`). |
| 2 | Landing "Get Started" / "Login" buttons did nothing. | The CTAs used a `console.log` placeholder instead of routing. | Wired `Navbar/Hero/PricingSection/CTASection` to `useNavigate()`; verified by clicking them in a headless browser. |
| 3 | Sprint 2 PDF missing / wrong content. | No `SPRINT_REPORT.md` existed for sprint-02 and no PDF had been built. | Wrote this report and rebuilt `docs/sprints/sprint-02/sprint-02.pdf` with `build_pdf.py 2`. |

---

## 8. Testing results

**Database** — `check_db.py`: both `DATABASE_URL` (:6543) and `DIRECT_URL`
(:5432) return `[ OK ]` against Supabase PostgreSQL 17.6.

**Frontend + auth (headless Chromium, `docs/tools/capture_screenshots_sprint02.py`):**

```
PASS  Landing page renders
PASS  Navbar 'Get Started' navigates to /register
PASS  Navbar 'Login' navigates to /login
PASS  'Forgot password?' navigates to /forgot-password
PASS  Register logs in and opens /dashboard
PASS  Dashboard shows the registered email
PASS  Dashboard shows the role
PASS  Session persists after reload
PASS  Logout returns to landing
PASS  Login with existing account opens /dashboard
PASS  Guest visiting /dashboard is redirected to /login
PASS  CTA-section 'Get Started' navigates to /register

==== 12/12 checks passed ====
```

> Re-verified during the 2026-06-20 Stitch retrofit. "Session persists after
> reload" exercises the new **Remember me** default (tokens in `localStorage`).

(The throwaway test account created during this run was deleted from the
database afterward.)

---

## 9. Final verification checklist

**Database**
- [x] `check_db.py` returns OK (both Supabase URLs)
- [x] Running backend uses Supabase PostgreSQL
- [x] Alembic uses Supabase PostgreSQL (`DIRECT_URL`)
- [x] Docs no longer say SQLite is the main DB

**Frontend**
- [x] Get Started opens `/register`
- [x] Login opens `/login`
- [x] Register works
- [x] Login works
- [x] Dashboard opens after auth
- [x] Logout works

**Stitch retrofit extras**
- [x] Login + Register designed in Stitch and implemented (see `STITCH_DESIGN.md`)
- [x] "Remember me" persists the session across reloads (localStorage) when checked
- [x] Password show/hide toggle works on Login and Register
- [x] "Forgot password?" routes to the honest `/forgot-password` placeholder
- [x] Social login intentionally omitted (no OAuth backend)
- [x] `npm run build` succeeds (105 modules, 0 errors)

**PDF**
- [x] `docs/sprints/sprint-02/sprint-02.pdf` exists
- [x] PDF includes the corrected database explanation
- [x] PDF includes the landing button fix
- [x] PDF includes screenshots

**Sprint 3 has not been started.**
