# MVC Chapter — Sprint 2: Authentication

## Sprint title
**Sprint 02 — Authentication** (Supabase `users` table, JWT login/register/refresh,
React auth UI with protected routes).

## MVC Overview

This sprint is the clearest example of **Model–View–Controller** in XQuesty
because it touches all three layers, on both the backend and the frontend.

| Layer | Question it answers | Sprint 2 files |
|-------|---------------------|----------------|
| **Model** | *What is the data and how is it stored/shaped?* | `models/user.py`, `schemas/user.py`, `schemas/token.py`, the Alembic migration, `core/database.py` — plus, on the frontend, `context/AuthContext.jsx` and `services/authApi.js` |
| **View** | *What does the user see?* | `pages/Register.jsx`, `pages/Login.jsx`, `pages/Dashboard.jsx` |
| **Controller** | *What receives the request and coordinates the logic?* | `routers/auth.py`, `services/auth_service.py`, `core/deps.py`, `core/security.py`, `app/main.py` — plus, on the frontend, `components/RequireAuth.jsx` and the page `onSubmit` handlers + `App.jsx` routing |

> **FastAPI + React note.** In a classic MVC web framework the "View" is a
> server-rendered template. Here the **View is the React frontend**, the
> **Controller is the FastAPI request layer (routers/services/deps)** *and* the
> React control logic (handlers, route guard, routing), and the **Model is the
> data layer** on both sides (ORM + Pydantic on the backend; API client + state
> on the frontend).

---

## Model Files

### File
`backend/app/models/user.py`

**Why it is Model:**
It defines the persistent data structure — the SQLAlchemy ORM class that maps
Python objects to the `users` table. It describes *what user data is and how it
is stored*, with no HTTP or UI logic.

**Purpose:**
Declares the `users` table columns (`id`, `email`, `password_hash`, `role`,
`is_active`, `created_at`, `updated_at`) and the `UserRole` enum.

**Important code:**
```python
class User(Base):
    __tablename__ = "users"
    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    email: Mapped[str] = mapped_column(String(255), unique=True, index=True, nullable=False)
    password_hash: Mapped[str] = mapped_column(String(255), nullable=False)
    role: Mapped[str] = mapped_column(String(20), nullable=False, default=UserRole.CANDIDATE.value)
    is_active: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
```

**Screenshot:**
![Model — User ORM model](screenshots/06-mvc-model-user-code.png)

**Explanation:**
Every other layer depends on this shape. Controllers read/write `User` objects;
the database stores them; the migration created the matching table. Note it
stores a `password_hash`, **never** a raw password.

---

### File
`backend/app/schemas/user.py`

**Why it is Model:**
Pydantic schemas are data-shape definitions. They describe and validate the
structure of data crossing the API boundary — part of the Model layer, kept
separate from the table model.

**Purpose:**
`UserCreate` is the registration input shape (with the raw password and an
8-char minimum); `UserOut` is the safe output shape (no password/hash).

**Important code:**
```python
class UserCreate(BaseModel):
    email: EmailStr
    password: str = Field(min_length=8, max_length=72)
    role: UserRole = UserRole.CANDIDATE

class UserOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    email: EmailStr
    role: UserRole
    is_active: bool
    created_at: datetime
```

**Screenshot:**
![Model — User schemas](screenshots/07-mvc-model-user-schemas-code.png)

**Explanation:**
Two schemas for one entity is a deliberate security boundary: the *input* shape
accepts a password, the *output* shape can never leak the hash. This is the
"Model defines the data contract" idea made concrete.

---

### File
`backend/app/schemas/token.py`

**Why it is Model:**
Pure data structures describing the JWT responses and refresh body.

**Purpose:**
`Token` (access + refresh), `AccessToken` (access only), `RefreshRequest` (the
refresh body).

**Important code:**
```python
class Token(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"
```

**Screenshot:**
![Model — Token schemas](screenshots/08-mvc-model-token-schemas-code.png)

**Explanation:**
These shape the auth responses so the frontend Model (`authApi.js`) knows
exactly what fields to read and store.

---

### File
`backend/alembic/versions/adedd0d2c7e9_create_users_table.py`

**Why it is Model:**
A migration is a versioned change to the database schema — it physically creates
the `users` table that the ORM model maps to. It is part of how the Model is
persisted.

**Purpose:**
Creates the `users` table (and its indexes) in Supabase PostgreSQL.

**Important code:**
```python
def upgrade() -> None:
    op.create_table(
        "users",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("email", sa.String(length=255), nullable=False),
        sa.Column("password_hash", sa.String(length=255), nullable=False),
        ...
    )
    op.create_index(op.f("ix_users_email"), "users", ["email"], unique=True)
```

**Screenshot:**
![Model — users table migration](screenshots/09-mvc-model-users-migration-code.png)
![Model — users table in Supabase](screenshots/10-mvc-model-users-table.png)

**Explanation:**
The model (`User`) is the Python view of the data; the migration is how that
shape becomes a real table. Run with `alembic upgrade head` against `DIRECT_URL`.

---

### File
`backend/app/core/database.py`

**Why it is Model:**
The data-access plumbing — engine, session factory, `Base`, and `get_db()`. It is
the foundation the ORM models are built on and the channel Controllers use to
read/write.

**Purpose:**
Open the connection pool to Supabase, hand short-lived sessions to endpoints, and
provide the `Base` every model inherits from.

**Important code:**
```python
engine = create_engine(settings.DATABASE_URL, pool_pre_ping=True, future=True)
SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False, future=True)
Base = declarative_base()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
```

**Screenshot:**
![Model — database session/config](screenshots/11-mvc-model-database-code.png)

**Explanation:**
Controllers never create connections themselves — they ask for `get_db()`. This
keeps data access in the Model layer.

---

### File (frontend Model)
`frontend/src/context/AuthContext.jsx`

**Why it is Model:**
This React Context is the client-side **state store** — the shared source of
truth for "who is logged in". Per XQuesty's frontend mapping, context/state is
Model. It delegates all network/storage to `authApi.js`.

**Purpose:**
Holds `{ user, loading, isAuthenticated }`, restores the session on load, and
exposes `login` / `register` / `logout` actions.

**Important code:**
```jsx
const [user, setUser] = useState(null);
const login = useCallback(async (email, password, remember = true) => {
  await apiLogin({ email, password, remember });  // remember -> token persistence
  const me = await getMe();
  setUser(me);
  return me;
}, []);
```

**Screenshot:**
![Model — AuthContext state](screenshots/12-mvc-model-authcontext-code.png)

**Explanation:**
Views read this state via `useAuth()`; the `RequireAuth` Controller reads it to
guard routes. The store itself doesn't render UI — it holds data.

---

### File (frontend Model)
`frontend/src/services/authApi.js`

**Why it is Model:**
The API client + token storage layer — it owns how auth data is fetched from the
backend and how JWTs are persisted in `localStorage`.

**Purpose:**
`tokenStore` (a **localStorage / sessionStorage** wrapper — see "Remember me"
below), an axios instance that auto-attaches the access token and auto-refreshes
on 401, and the five calls (`registerUser`, `login`, `logout`, `refresh`, `getMe`).

**Important code:**
```js
export const tokenStore = {
  get access() { return localStorage.getItem(ACCESS_KEY) || sessionStorage.getItem(ACCESS_KEY); },
  // remember === true -> localStorage (persists), false -> sessionStorage (tab-only),
  // omitted -> keep current location (used by silent token refresh)
  set(access, refresh, remember) { /* choose storage, then persist */ },
  clear() { /* remove from BOTH storages */ },
};

export async function login({ email, password, remember = true }) {
  /* ...POST /auth/login... */
  tokenStore.set(data.access_token, data.refresh_token, remember);
}
```

**Screenshot:**
![Model — authApi client + token storage](screenshots/13-mvc-model-authapi-code.png)

**Explanation:**
This is the frontend's "how we talk to data" layer. Views and the AuthContext
never call `fetch`/`axios` directly — they go through this Model. **"Remember me"
is a Model concern:** it decides *where* the JWTs live — `localStorage` (survives
a browser restart) when checked, `sessionStorage` (cleared when the tab closes)
when not. Reads transparently check both, so the rest of the app is unaffected.

---

## View Files

### File
`frontend/src/pages/Register.jsx`

**Why it is View:**
It is the screen the user sees and interacts with to create an account — the JSX
markup is presentation. (Its `onSubmit` handler is the inline Controller part.)

**Purpose:**
Render the registration form (email, password, role) and show errors.

**Important code:**
```jsx
<form onSubmit={onSubmit} className="mt-6 space-y-4" noValidate>
  <input id="email" name="email" type="email" ... />
  <input id="password" name="password" type={showPw ? "text" : "password"} minLength={8} ... />
  <select id="role" name="role" ...>
    <option value="candidate">Candidate (looking for jobs)</option>
    <option value="recruiter">Recruiter (hiring)</option>
  </select>
  <button type="submit">Create account</button>
</form>
```

**Screenshot:**
![View — Register page](screenshots/02-register-page.png)

**Explanation:**
A user-facing form is the textbook "View". It collects input and displays
feedback; the actual work is delegated to the Controller handler + Model.

---

### File
`frontend/src/pages/Login.jsx`

**Why it is View:**
The login screen the user sees (email + password). Presentation, with an inline
Controller handler.

**Purpose:**
Render the login form and surface 401 errors. The form also carries the
Stitch-design extras: a **password show/hide toggle**, a **"Forgot password?"**
link, and a **"Remember me"** checkbox.

**Important code:**
```jsx
<form onSubmit={onSubmit} className="mt-6 space-y-4" noValidate>
  <input id="email" name="email" type="email" ... />
  {/* password field + eye toggle + "Forgot password?" link */}
  <input id="password" name="password" type={showPw ? "text" : "password"} ... />
  <label><input type="checkbox" checked={remember} ... /> Remember me on this device</label>
  <button type="submit">{submitting ? "Logging in..." : "Log in"}</button>
</form>
// onSubmit -> login(email, password, remember)   // remember threads to the Model
```

**Screenshot:**
![View — Login page](screenshots/03-login-page.png)

**Explanation:**
On success the handler navigates to the originally-requested page (remembered by
`RequireAuth`) or `/dashboard`. The `remember` checkbox value is passed to the
`login` action, which the Model uses to choose token storage.

---

### File
`frontend/src/pages/ForgotPassword.jsx`

**Why it is View:**
A static informational screen reached from the Login page's "Forgot password?"
link. It has no Controller handler and no Model calls — pure presentation.

**Purpose:**
Honestly communicate that self-service password reset is **not yet built** (it
needs a backend reset-token endpoint + transactional email), point the user to
support, and link back to login — instead of showing a fake form that does nothing.

**Important code:**
```jsx
<h1>Reset your password</h1>
<p>Self-service password reset is coming soon.</p>
<Link to="/login">Back to log in</Link>
```

**Screenshot:**
![View — Forgot password (placeholder)](screenshots/06-forgot-password-page.png)

**Explanation:**
When the reset backend lands in a later sprint, this View becomes the real
email-entry form (with its own Controller handler + Model call).

---

### File
`frontend/src/pages/Dashboard.jsx`

**Why it is View:**
The protected screen showing the authenticated user's email and role.

**Purpose:**
Display `user.email` / `user.role` (read from the AuthContext Model) and a logout
button.

**Important code:**
```jsx
const { user, logout } = useAuth();
// ...
<div className="text-sm text-muted">Email</div>
<div className="mt-1 font-semibold text-ink">{user?.email}</div>
```

**Screenshot:**
![View — Dashboard (authenticated)](screenshots/04-dashboard-authenticated.png)

**Explanation:**
A View that simply renders Model data. It only renders because the `RequireAuth`
Controller allowed it through.

---

## Controller Files

### File
`backend/app/routers/auth.py`

**Why it is Controller:**
A FastAPI router receives HTTP requests, validates input via schemas, delegates
to the service layer, and shapes the response. It coordinates Model and View.

**Purpose:**
Exposes `POST /auth/register`, `POST /auth/login`, `POST /auth/refresh`,
`POST /auth/logout`, `GET /auth/me`.

**Important code:**
```python
@router.post("/register", response_model=UserOut, status_code=201)
def register(data: UserCreate, db: Session = Depends(get_db)):
    return auth_service.register_user(db, data)

@router.post("/login", response_model=Token)
def login(form: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    user = auth_service.authenticate_user(db, form.username, form.password)
    return Token(access_token=create_access_token(user.id, user.role),
                 refresh_token=create_refresh_token(user.id, user.role))
```

**Screenshot:**
![Controller — auth router](screenshots/14-mvc-controller-auth-router-code.png)

**Explanation:**
The router holds *no* business rules and *no* data — it wires the request to the
service (logic) and the schema (data shape). That is exactly the Controller role.

---

### File
`backend/app/services/auth_service.py`

**Why it is Controller:**
The business-logic layer the router delegates to. It sits between the HTTP layer
and the Model, keeping routers thin.

**Purpose:**
`register_user` (reject duplicate email, hash password, insert), `authenticate_user`
(verify credentials), `get_user_by_email`.

**Important code:**
```python
def register_user(db: Session, data: UserCreate) -> User:
    if get_user_by_email(db, data.email):
        raise HTTPException(status_code=409, detail="Email already registered")
    user = User(email=data.email, password_hash=hash_password(data.password), role=data.role.value)
    db.add(user); db.commit(); db.refresh(user)
    return user
```

**Screenshot:**
![Controller — auth service](screenshots/15-mvc-controller-auth-service-code.png)

**Explanation:**
This is the "coordinate logic" part of the Controller: it applies rules, calls
`security.py` to hash, and uses the Model (`User`) to persist.

---

### File
`backend/app/core/security.py`

**Why it is Controller:**
Cryptographic *logic* (how to hash and how to sign tokens). It is application
logic, not stored data, so it belongs to the Controller side.

**Purpose:**
`hash_password`/`verify_password` (bcrypt) and `create_access_token`/
`create_refresh_token`/`decode_token` (JWT).

**Important code:**
```python
def create_access_token(subject, role) -> str:
    return _create_token(subject, role, "access",
                         timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES))
```

**Screenshot:**
![Controller — security helpers](screenshots/16-mvc-controller-security-code.png)

**Explanation:**
The service and deps call these helpers; nothing else touches bcrypt/jose. Logic
lives in the Controller layer, isolated for reuse and testing.

---

### File
`backend/app/core/deps.py`

**Why it is Controller:**
FastAPI dependencies that gate requests — extract the bearer token, resolve the
current user, enforce roles. Pure request-coordination logic injected into
routers.

**Purpose:**
`get_current_user` (decode access token → load `User` or 401) and `require_role`.

**Important code:**
```python
def get_current_user(token: str = Depends(oauth2_scheme), db: Session = Depends(get_db)) -> User:
    payload = decode_token(token)
    if payload.get("type") != "access": raise credentials_error
    user = db.query(User).filter(User.id == int(payload.get("sub"))).first()
    if user is None or not user.is_active: raise credentials_error
    return user
```

**Screenshot:**
![Controller — auth dependencies](screenshots/17-mvc-controller-deps-code.png)

**Explanation:**
`/auth/me` and `/auth/logout` depend on this. It guards the *backend* the way
`RequireAuth` guards the *frontend*.

---

### File
`backend/app/main.py`

**Why it is Controller:**
The application entry point / composition root — it creates the app, wires CORS,
and mounts the auth router.

**Purpose:**
Assemble the Controller layer and expose health endpoints.

**Important code:**
```python
app = FastAPI(title=settings.APP_NAME, version="0.1.0")
app.add_middleware(CORSMiddleware, allow_origins=[settings.FRONTEND_ORIGIN], ...)
app.include_router(auth.router)
```

**Screenshot:**
![Controller — app entry point](screenshots/18-mvc-controller-main-code.png)

**Explanation:**
Without `include_router(auth.router)` none of the `/auth/*` endpoints would exist.
This is where Controllers are registered.

---

### File (frontend Controller)
`frontend/src/components/RequireAuth.jsx`

**Why it is Controller:**
Protected-route / navigation logic. It reads auth state from the Model and
decides: wait, redirect to `/login`, or render the protected View.

**Purpose:**
Guard `/dashboard`.

**Important code:**
```jsx
if (loading) return <div>Loading...</div>;
if (!isAuthenticated) return <Navigate to="/login" state={{ from: location }} replace />;
return children;
```

**Screenshot:**
![Controller — RequireAuth route guard](screenshots/19-mvc-controller-requireauth-code.png)
![Controller — protected route redirect in action](screenshots/05-protected-route-redirect.png)

**Explanation:**
Pure control flow — it renders almost no UI. It is the frontend twin of the
backend `deps.get_current_user`.

---

### File (frontend Controller)
`frontend/src/App.jsx`

**Why it is Controller:**
The route table is navigation control logic — it maps URLs to View pages and
applies the `RequireAuth` guard.

**Purpose:**
Declare `/`, `/login`, `/register`, `/forgot-password`, and the protected
`/dashboard`.

**Important code:**
```jsx
<Route path="/forgot-password" element={<ForgotPassword />} />
<Route path="/dashboard" element={<RequireAuth><Dashboard /></RequireAuth>} />
```

**Screenshot:**
![Controller — route table](screenshots/20-mvc-controller-app-routes-code.png)

**Explanation:**
Routing decides *which View renders for which URL* — a Controller concern.

---

## MVC Flow

End-to-end registration → login → protected dashboard:

```
VIEW            Register.jsx  (user fills email/password/role, submits)
  | onSubmit handler (frontend Controller)
  v
MODEL (fe)      authApi.registerUser()  --> HTTP POST /auth/register
  |
  v
CONTROLLER (be) routers/auth.py  register()
  | validates UserCreate (Model schema), delegates ->
  v
CONTROLLER (be) services/auth_service.register_user()
  | hashes password via security.py (Controller logic)
  v
MODEL (be)      User ORM  --> INSERT into users table (Supabase)
  |
  v  returns UserOut (Model schema, no password)
CONTROLLER (be) responds 201
  |
  v
MODEL (fe)      AuthContext auto-logs in -> authApi.login() -> stores JWTs
  |
  v
CONTROLLER (fe) Register.jsx navigates to /dashboard; App.jsx routing +
                RequireAuth guard allow it (reads AuthContext Model)
  |
  v
VIEW            Dashboard.jsx renders user.email / user.role
```

**One-line summary:** the **View** collects input, a **Controller** validates and
coordinates, the **Model** stores/returns data, and a **View** shows the result.
