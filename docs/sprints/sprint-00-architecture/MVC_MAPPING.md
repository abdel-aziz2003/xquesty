# MVC Chapter — Sprint 0: Architecture & Project Setup

## Sprint title
**Sprint 00 — Architecture & Project Setup** (the foundation: FastAPI backend
skeleton, React + Vite frontend skeleton, run scripts, and the docs system).

## MVC Overview

Sprint 0 builds the **skeleton** of the MVC architecture rather than a full
feature. There are no database tables yet, so the "Model" here is the data-access
*plumbing* (config + database session) plus the frontend API client. The single
endpoint (`/health`) is the first Controller, and the Sprint 0 `Home.jsx` page is
the first View.

| Layer | Sprint 0 files |
|-------|----------------|
| **Model** | `backend/app/core/config.py`, `backend/app/core/database.py`, `frontend/src/services/api.js` |
| **View** | `frontend/src/pages/Home.jsx` (+ `App.css`) |
| **Controller** | `backend/app/main.py` |

> The folders `app/models/`, `app/schemas/`, `app/routers/`, `app/services/` are
> created empty in Sprint 0 — deliberate "homes" so the MVC layers have a place
> to grow into. They fill up from Sprint 1 onward.

---

## Model Files

### File
`backend/app/core/config.py`

**Why it is Model:**
It is the configuration **data** of the system — a typed `Settings` structure
loaded and validated from `.env`. It holds values (DB URLs, secret key, CORS
origin), not request logic, so it sits in the data/Model layer.

**Purpose:**
Provide one validated, cached `settings` object used everywhere.

**Important code:**
```python
class Settings(BaseSettings):
    APP_NAME: str = "XQuesty API"
    DATABASE_URL: str = ""    # transaction pooler — used by the app
    DIRECT_URL: str = ""      # direct connection — used by Alembic
    FRONTEND_ORIGIN: str = "http://localhost:5173"

settings = get_settings()     # import-ready singleton
```

**Screenshot:**
![Model — config / Settings](screenshots/08-mvc-model-config-code.png)

**Explanation:**
Both the Model (`database.py`) and the Controller (`main.py`) read from this one
settings object instead of calling `os.getenv` everywhere.

---

### File
`backend/app/core/database.py`

**Why it is Model:**
It is the database session/config — the engine, session factory, `Base`, and
`get_db()`. This is the data-access foundation the future ORM models build on.

**Purpose:**
Create the connection pool to Supabase and hand sessions to endpoints.

**Important code:**
```python
engine = create_engine(settings.DATABASE_URL, pool_pre_ping=True, future=True)
SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False, future=True)
Base = declarative_base()
```

**Screenshot:**
![Model — database session/config](screenshots/09-mvc-model-database-code.png)

**Explanation:**
In Sprint 0 there are no tables yet, but this is where the Model layer is rooted;
`User` (Sprint 2) inherits from this `Base`.

---

### File (frontend Model)
`frontend/src/services/api.js`

**Why it is Model:**
The frontend API client — it encapsulates *how* the app reaches the backend. No
UI, no event handling: it is the frontend data-access layer.

**Purpose:**
Expose `getApiHealth()` for the View to call.

**Important code:**
```js
const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || "http://localhost:8000";

export async function getApiHealth() {
  const response = await fetch(`${API_BASE_URL}/health`);
  if (!response.ok) throw new Error(`Backend responded with ${response.status}`);
  return response.json();
}
```

**Screenshot:**
![Model — frontend API client](screenshots/12-mvc-model-api-client-code.png)

**Explanation:**
Keeping the base URL and fetch details in one Model file means Views never
hard-code endpoints.

---

## View Files

### File
`frontend/src/pages/Home.jsx`

**Why it is View:**
It is the screen the user sees in Sprint 0 — it renders the app name and the live
backend status. Presentation tied to a route.

**Purpose:**
Prove the frontend runs and can reach the backend.

**Important code:**
```jsx
const [backendStatus, setBackendStatus] = useState("checking...");
useEffect(() => {
  getApiHealth()
    .then((data) => setBackendStatus(data.status === "ok" ? "online" : "unexpected"))
    .catch(() => setBackendStatus("offline (is the backend running?)"));
}, []);
return (<main className="home"><h1>XQuesty</h1>...</main>);
```

**Screenshot:**
![View — Home page (backend status)](screenshots/06-frontend-home.png)

**Explanation:**
The View *displays* the result; the `useEffect` is a small Controller-style
trigger that calls the Model (`api.js`). It does not know *how* the request is
made — that is the Model's job.

---

## Controller Files

### File
`backend/app/main.py`

**Why it is Controller:**
It is the application entry point and the first request-handling layer — it
creates the FastAPI app, wires CORS, and defines the `/` and `/health` endpoints.

**Purpose:**
Boot the API and answer health checks.

**Important code:**
```python
app = FastAPI(title=settings.APP_NAME, version="0.1.0")
app.add_middleware(CORSMiddleware, allow_origins=[settings.FRONTEND_ORIGIN], ...)

@app.get("/health", tags=["Health"])
def health_check():
    return {"status": "ok"}
```

**Screenshot:**
![Controller — app entry + health endpoint](screenshots/10-mvc-controller-main-code.png)
![Controller — /health response](screenshots/04-backend-health.png)

**Explanation:**
A Controller receives a request and returns a response. `/health` is the simplest
possible Controller — it coordinates nothing yet, but it establishes the layer.

---

## MVC Flow

The Sprint 0 "are we wired up?" flow:

```
VIEW            Home.jsx mounts
  | useEffect trigger (controller-style)
  v
MODEL (fe)      api.getApiHealth()  --> HTTP GET /health
  |
  v
CONTROLLER (be) main.py health_check()  --> returns {"status": "ok"}
  |
  v
MODEL (fe)      api.js parses JSON
  |
  v
VIEW            Home.jsx shows "Backend status: online"
```

**One-line summary:** even with no database, the skeleton already demonstrates
View → Model → Controller → Model → View — the same path every later feature
follows.
