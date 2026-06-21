# Sprint 2 — Folder Structure (Database + Authentication)

**NEW** = created this sprint, **EDIT** = modified. This sprint touches BOTH
backend and frontend.

## Backend

```
backend/
├── .env                              EDIT  (you add Supabase URLs + SECRET_KEY)
├── requirements.txt                  EDIT  (add auth deps)
├── alembic.ini                       NEW   Alembic config (uses DIRECT_URL)
├── alembic/
│   ├── env.py                        NEW   migration environment (Base.metadata)
│   ├── script.py.mako                NEW   migration template
│   └── versions/
│       └── xxxx_create_users.py      NEW   first migration (auto-generated)
└── app/
    ├── main.py                       EDIT  (include the auth router)
    ├── core/
    │   ├── config.py                 (already has SECRET_KEY, DB URLs)
    │   ├── database.py               (already has engine/SessionLocal/Base/get_db)
    │   ├── security.py               NEW   password hashing + JWT create/verify
    │   └── deps.py                   NEW   oauth2 scheme, get_current_user, role guards
    ├── models/
    │   └── user.py                   NEW   User model + UserRole enum
    ├── schemas/
    │   ├── user.py                   NEW   UserCreate, UserOut
    │   └── token.py                  NEW   Token, TokenPayload, RefreshRequest
    ├── services/
    │   └── auth_service.py           NEW   register_user, authenticate_user
    └── routers/
        └── auth.py                   NEW   /auth/register, /login, /refresh, /logout, /me
```

**New backend dependencies (`requirements.txt`):**
```
python-jose[cryptography]   # encode/decode JWT
bcrypt                      # password hashing (used directly)
python-multipart            # OAuth2 form parsing for /auth/login
email-validator             # validates Pydantic EmailStr
```

## Frontend

```
frontend/
├── package.json                      EDIT  (react-router-dom, axios)
└── src/
    ├── main.jsx                      EDIT  (wrap app in BrowserRouter + AuthProvider)
    ├── App.jsx                       EDIT  (define <Routes>)
    ├── context/
    │   └── AuthContext.jsx           NEW   auth state, persistence, useAuth() hook
    ├── services/
    │   └── authApi.js                NEW   axios instance + register/login/refresh/me/logout
    ├── components/
    │   ├── RequireAuth.jsx           NEW   protected-route wrapper
    │   └── landing/
    │       ├── Navbar.jsx            EDIT  (real navigation; logout when authed)
    │       ├── Hero.jsx              EDIT  (Get Started -> /register)
    │       ├── PricingSection.jsx    EDIT  (CTAs -> /register)
    │       └── CTASection.jsx        EDIT  (CTAs -> /register, /login)
    └── pages/
        ├── Login.jsx                 NEW   login form
        ├── Register.jsx              NEW   register form (role select)
        └── Dashboard.jsx             NEW   protected page: shows user + logout
```

**New frontend dependencies:**
```
react-router-dom   # client-side routing
axios              # HTTP client with interceptors
```

## What imports what (auth happy path)
```
Login.jsx ─► useAuth().login() ─► services/authApi.login()
                                      └─ POST /auth/login (axios)
AuthContext stores tokens (localStorage) ─► axios interceptor attaches Bearer
RequireAuth reads useAuth().user ─► allows or redirects to /login
```

## File count for Sprint 2
| Area | New | Edited |
|------|-----|--------|
| Backend code | 7 (.py) + 3 Alembic + 1 migration | `main.py`, `requirements.txt`, `.env` |
| Frontend code | 6 (.jsx/.js) | `main.jsx`, `App.jsx`, 4 landing components, `package.json` |

Each file will be explained in `SPRINT_REPORT.md` as it is built.
