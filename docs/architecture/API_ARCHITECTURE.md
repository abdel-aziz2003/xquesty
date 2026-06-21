# XQuesty — API Architecture

> **Audience:** a student learning backend engineering.
> **Goal:** understand how the XQuesty API is built, how a request flows
> through it, and what the API will look like as the project grows.
>
> **Reality check before we start:** today (Sprint 0) the backend exposes
> **only two endpoints** — `GET /` and `GET /health`. Everything else in this
> document (auth, candidates, jobs, matching, ...) is **planned** and shown so
> you can see where we are heading. Sections that describe future work are
> clearly labelled. Don't go looking for `/jobs` in the code yet — it isn't there.

---

## 1. What is an API / REST primer

**API** stands for *Application Programming Interface*. It is a contract: a set
of rules that lets one program talk to another. When the XQuesty React frontend
needs the list of jobs, it does not reach into the database itself — it asks the
backend API, and the API answers. The API is the *front door* to the backend.

Our API is a **web API** spoken over **HTTP** (the same protocol your browser
uses to load pages). It follows a style called **REST** (Representational State
Transfer). REST is not a law or a library — it is a set of conventions that make
APIs predictable. Once you know the conventions, you can guess how an endpoint
behaves without reading its code.

REST is built on three ideas:

### Resources

A **resource** is a "thing" the API manages: a job, a candidate, a company.
Each resource is addressed by a **URL** (a path). Conventions:

- Use **nouns**, not verbs, for paths. `GET /jobs` — *not* `GET /getJobs`.
  The HTTP verb already says what you're doing; the path says *to what*.
- Use **plural** names for collections: `/jobs` is "all jobs",
  `/jobs/42` is "the single job whose id is 42".
- Nest when there is a clear parent/child relationship:
  `/jobs/42/applications` = "the applications belonging to job 42".

### Verbs (HTTP methods)

The **verb** says what action you want to take on the resource. The same URL
behaves differently depending on the verb:

| Verb     | Meaning                                  | Example                         |
|----------|------------------------------------------|---------------------------------|
| `GET`    | Read. Never changes data.                | `GET /jobs/42` → read job 42    |
| `POST`   | Create a new resource.                    | `POST /jobs` → create a job     |
| `PUT`    | Replace a resource entirely.              | `PUT /jobs/42` → overwrite job 42 |
| `PATCH`  | Update part of a resource.                | `PATCH /jobs/42` → change title only |
| `DELETE` | Remove a resource.                        | `DELETE /jobs/42` → delete job 42 |

`GET` is **safe** (it doesn't modify anything) and, along with `PUT` and
`DELETE`, **idempotent** (doing it twice has the same effect as doing it once).
`POST` is *not* idempotent — two `POST /jobs` calls create two jobs.

### Status codes

Every HTTP response carries a **status code**: a 3-digit number that tells the
caller, at a glance, what happened. `2xx` = success, `4xx` = "you (the client)
made a mistake", `5xx` = "the server broke". These are the codes XQuesty uses:

| Code | Name                  | When XQuesty returns it                                              |
|------|-----------------------|----------------------------------------------------------------------|
| 200  | OK                    | A successful `GET`, or a `PUT`/`PATCH` that returns the updated item. |
| 201  | Created               | A `POST` that created a new resource (e.g. registered a user).       |
| 204  | No Content            | Success, but there is nothing to send back (e.g. a `DELETE`).        |
| 400  | Bad Request           | The request was malformed in a way our code rejected on purpose.     |
| 401  | Unauthorized          | You are **not authenticated** — no/invalid token. "Who are you?"     |
| 403  | Forbidden             | You **are** authenticated but **not allowed** to do this. "Not you." |
| 404  | Not Found             | The resource (or URL) does not exist.                                |
| 409  | Conflict              | The request clashes with current state (e.g. email already used).    |
| 422  | Unprocessable Entity  | Validation failed — the body's shape/types are wrong. **FastAPI auto-returns this.** |

> The 401 vs 403 distinction trips up everyone at first. **401 = we don't know
> who you are.** **403 = we know who you are, and you can't do that.**

---

## 2. FastAPI in One Page

XQuesty's backend is built with **FastAPI**, a modern Python web framework.
Four things make it a good fit for a learning project:

1. **It's ASGI-based.** ASGI (*Asynchronous Server Gateway Interface*) is the
   modern Python standard for web servers that can handle many requests
   concurrently using `async`/`await`. FastAPI is the framework; a server like
   **uvicorn** actually runs it. We launch it with:

   ```bash
   uvicorn app.main:app --reload
   ```

   That means "import `app/main.py`, find the object called `app`, and serve it."

2. **Path operations.** You declare an endpoint by decorating a function:

   ```python
   @app.get("/health", tags=["Health"])
   def health_check():
       return {"status": "ok"}
   ```

   `@app.get("/health")` is a **path operation decorator**. The combination of a
   path (`/health`) and a verb (`get`) is a **path operation**, and the function
   below it is the **path operation function** (the handler).

3. **Automatic interactive docs.** FastAPI reads your code — paths, verbs, type
   hints, Pydantic schemas — and generates live documentation at `/docs`
   (Swagger UI) and `/redoc`. You don't write these by hand; they can't drift
   out of date because they *are* the code. (Section 11.)

4. **Automatic validation.** Because you describe request bodies with **type
   hints** and **Pydantic** models, FastAPI checks incoming data for you. If the
   data is the wrong shape or type, FastAPI replies `422` *before your code even
   runs*. You write the shape once; validation is free.

---

## 3. The Request Lifecycle

Let's trace a single request from the browser all the way to the database and
back. Understanding this flow is the single most useful mental model in backend
work. (The example below uses a *future* `GET /jobs/42`; in Sprint 0 the same
flow applies but skips the DB and service steps.)

```
  ┌─────────────┐
  │   Browser   │  GET /jobs/42   (Authorization: Bearer <jwt>)
  │ (frontend,  │
  │  :5173)     │
  └──────┬──────┘
         │  HTTP request crosses origins (5173 -> 8000)
         ▼
  ┌─────────────────────────────────────────────────────────┐
  │ 1. CORS middleware                                        │
  │    Is http://localhost:5173 an allowed origin? Yes.       │
  │    Adds CORS headers so the browser accepts the reply.    │
  └──────┬────────────────────────────────────────────────────┘
         ▼
  ┌─────────────────────────────────────────────────────────┐
  │ 2. Router (path operation)                                │
  │    Matches GET /jobs/{id} -> the get_job() handler.       │
  └──────┬────────────────────────────────────────────────────┘
         ▼
  ┌─────────────────────────────────────────────────────────┐
  │ 3. Dependencies resolve (Depends(...))                    │
  │    get_db()           -> opens a DB session               │
  │    get_current_user() -> decodes the JWT (later sprints)  │
  └──────┬────────────────────────────────────────────────────┘
         ▼
  ┌─────────────────────────────────────────────────────────┐
  │ 4. Pydantic validation                                    │
  │    Path/query params and (for POST/PUT) the JSON body are │
  │    validated against schemas. Bad data -> 422, stop here. │
  └──────┬────────────────────────────────────────────────────┘
         ▼
  ┌─────────────────────────────────────────────────────────┐
  │ 5. Service (business logic)                               │
  │    job_service.get_job(db, 42). The router does NOT talk  │
  │    to the DB directly; the service does.                  │
  └──────┬────────────────────────────────────────────────────┘
         ▼
  ┌─────────────────────────────────────────────────────────┐
  │ 6. Model / Database (SQLAlchemy)                           │
  │    SELECT * FROM jobs WHERE id = 42; -> a Job model row.   │
  └──────┬────────────────────────────────────────────────────┘
         ▼
  ┌─────────────────────────────────────────────────────────┐
  │ 7. response_model serialization                           │
  │    The Job model is filtered/converted into a JobOut      │
  │    Pydantic schema -> only safe, declared fields survive. │
  └──────┬────────────────────────────────────────────────────┘
         ▼
  ┌─────────────────────────────────────────────────────────┐
  │ 8. JSON response                                          │
  │    200 OK  +  {"id": 42, "title": "...", ...}             │
  └──────┬────────────────────────────────────────────────────┘
         ▼
  ┌─────────────┐
  │   Browser   │  receives JSON, renders the page
  └─────────────┘
```

The key insight: **each stage has one job**. Middleware handles cross-cutting
concerns, the router handles HTTP, dependencies supply resources, Pydantic
guards the boundary, the service holds the logic, the model touches the DB, and
the response schema controls what leaks out. Keeping these separate is what
makes the codebase maintainable.

---

## 4. Routers, Services, Schemas

XQuesty follows a **layered architecture**. Each layer talks only to the layer
directly beneath it:

```
  Router    →  Service   →  Model
 (HTTP)       (logic)      (database)
   │
   └─ uses Schemas (Pydantic) to validate in and shape out
```

- **Router** — defines endpoints. It deals with *HTTP concerns only*: which path,
  which verb, which status code, parsing the request, choosing the response
  schema. It **validates input via Pydantic** and then **calls a service**. It
  must contain no business rules.
- **Service** — holds the **business logic** ("can this user apply twice?",
  "is the job still open?"). It talks to the **models**. It knows nothing about
  HTTP — no status codes, no request objects. This means the same service can be
  reused by a future CLI, a background job, or a test.
- **Schemas** — Pydantic v2 classes describing the *shape* of data crossing the
  API boundary: one for the **request** (what the client may send) and one for
  the **response** (what we promise to return).
- **Models** — SQLAlchemy classes mapping Python objects to database tables.

### Illustrative skeleton — *NOT YET BUILT*

> The code below is a **teaching example** of a future `/jobs` resource. It does
> not exist in the repository yet (Sprint 0 has only `/` and `/health`). It
> shows how the layers connect.

```python
# app/schemas/job.py  (illustrative)
from pydantic import BaseModel

class JobCreate(BaseModel):       # REQUEST schema: what the client sends
    title: str
    description: str
    location: str

class JobOut(BaseModel):          # RESPONSE schema: what we send back
    id: int
    title: str
    location: str
    model_config = {"from_attributes": True}  # allow building from an ORM object
```

```python
# app/services/job_service.py  (illustrative)
from sqlalchemy.orm import Session
from app.models.job import Job
from app.schemas.job import JobCreate

def create_job(db: Session, data: JobCreate) -> Job:
    job = Job(**data.model_dump())   # business logic lives here
    db.add(job)
    db.commit()
    db.refresh(job)
    return job
```

```python
# app/routers/jobs.py  (illustrative)
from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.schemas.job import JobCreate, JobOut
from app.services import job_service

router = APIRouter(prefix="/jobs", tags=["Jobs"])

@router.post("", response_model=JobOut, status_code=status.HTTP_201_CREATED)
def create_job(payload: JobCreate, db: Session = Depends(get_db)):
    # Router: HTTP in, validated `payload`, then delegate to the service.
    return job_service.create_job(db, payload)
```

Read it top to bottom: the **router** receives a validated `JobCreate`, hands it
to the **service**, the service builds a **model** and saves it, and the router
returns it through `response_model=JobOut` so only safe fields go out. The
router itself contains *no* logic — it just wires HTTP to the service.

Routers are then plugged into the app in `app/main.py` with
`app.include_router(jobs.router)`. (In Sprint 0, `main.py` has no routers yet —
the two endpoints are declared inline.)

---

## 5. Request vs Response Schemas

A common beginner mistake is to use **one** schema for both input and output.
XQuesty deliberately uses **two**, and the reason is worth internalising.

Consider a `User`. When someone **registers**, they send an email and a
**plain-text password**. But we must **never** store that password as-is, and we
must **never** send any password back. So the data going *in* and the data going
*out* are genuinely different shapes:

```python
class UserCreate(BaseModel):     # REQUEST
    email: str
    password: str                # plaintext, used once then hashed away

class UserOut(BaseModel):        # RESPONSE
    id: int
    email: str                   # note: NO password, NO password_hash
    model_config = {"from_attributes": True}
```

The database **model** has a `password_hash` column. If we returned the raw model
as JSON, that hash would leak to every client. That is a real security incident.

The fix is FastAPI's **`response_model`**. When a route declares
`response_model=UserOut`, FastAPI takes whatever your function returns (often the
full SQLAlchemy `User`) and **filters it down to exactly the fields declared in
`UserOut`** before serialising. Fields not in the response schema — like
`password_hash` — are silently dropped. The response schema is a **safety
filter**, not just documentation.

| Schema       | Direction | Purpose                                | Contains password? |
|--------------|-----------|----------------------------------------|--------------------|
| `UserCreate` | request   | validate what the client may send      | yes (plaintext, once) |
| `UserOut`    | response  | declare what we promise to return      | **never**          |

Rule of thumb: **separate request and response schemas by default.** The small
amount of extra typing buys you validation precision *and* leak protection.

---

## 6. Dependency Injection

**Dependency injection (DI)** sounds intimidating but means something simple:
instead of a function *creating* the things it needs, those things are *given*
to it. FastAPI does this with `Depends`.

```python
from fastapi import Depends

@router.get("/jobs")
def list_jobs(db: Session = Depends(get_db)):
    ...
```

You are telling FastAPI: "before you call `list_jobs`, run `get_db`, and pass
its result in as `db`." FastAPI **injects** the database session for you. Your
endpoint never opens or closes connections — it just *receives* a ready session.

Why bother?

- **No repetition.** Every route that needs the DB writes `Depends(get_db)`
  instead of copy-pasting connection setup.
- **Automatic cleanup.** `get_db` is a generator that `yield`s a session and
  closes it afterward, so connections are always released — even if the handler
  raises.
- **Testability.** In tests you can *override* `get_db` to return a fake/test
  database without touching the endpoint code.

Here is the dependency XQuesty already has, in `app/core/database.py`:

```python
def get_db():
    db = SessionLocal()
    try:
        yield db          # hand the session to the endpoint
    finally:
        db.close()        # always runs, even on error
```

**`get_db` exists now.** A second dependency, **`get_current_user`**, arrives in
Sprint 1+: it will read the JWT from the `Authorization` header, decode it, and
return the logged-in user — or raise `401`. Any route that writes
`user = Depends(get_current_user)` instantly becomes **protected**, because the
request can't reach the handler body without a valid token. That is the whole
trick to authentication in FastAPI: protection is *just a dependency*.

---

## 7. Authentication & Authorization

> **Conceptual — Sprint 1+.** None of these endpoints exist in Sprint 0. This
> section explains the *design* so the rest of the map makes sense.

**Authentication** = *who are you?* **Authorization** = *what are you allowed to
do?* XQuesty will use **JWT** (JSON Web Token) **bearer authentication**.

A JWT is a signed string carrying claims (e.g. the user id and an expiry). It is
*signed* by the server, so the server can later verify it wasn't tampered with —
without storing session state. The client sends it on every protected request in
the HTTP header:

```
Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...
```

"Bearer" means *whoever bears (holds) this token is treated as the user* — so
tokens must be kept secret, like a password.

The flow:

1. `POST /auth/register` — create an account (password is hashed before storage).
2. `POST /auth/login` — verify credentials, return **two** tokens:
   a short-lived **access token** (used on every request) and a longer-lived
   **refresh token** (used only to get a new access token).
3. `POST /auth/refresh` — exchange a valid refresh token for a fresh access
   token, so the user doesn't have to log in again every few minutes.
4. `GET /auth/me` — a **protected** route; returns the current user. It depends
   on `get_current_user`, so it only works with a valid access token.

| Method | Path             | Auth needed?      | Purpose                                  |
|--------|------------------|-------------------|------------------------------------------|
| POST   | `/auth/register` | no                | Create a new account → `201`             |
| POST   | `/auth/login`    | no                | Exchange credentials for access+refresh JWT |
| POST   | `/auth/refresh`  | refresh token     | Get a new access token                   |
| GET    | `/auth/me`       | yes (access token)| Return the currently logged-in user      |

**How a protected route works**, end to end:

```python
@router.get("/me", response_model=UserOut)
def me(current_user: User = Depends(get_current_user)):
    return current_user
```

1. Client sends `Authorization: Bearer <token>`.
2. `get_current_user` extracts the token, decodes/verifies its signature and
   expiry, looks up the user, and returns it — **or raises `401`** if anything
   is wrong.
3. Only if that succeeds does FastAPI call `me()`. *Authorization* (e.g. "is
   this user a recruiter?") is an extra check inside the dependency or service,
   raising `403` if the user is known but not permitted.

---

## 8. Current Endpoints (Sprint 0)

These are the **only two endpoints that actually exist today**, both defined
inline in `app/main.py` and tagged `Health`:

| Method | Path      | Tag    | Purpose                                            | Example response                                              |
|--------|-----------|--------|----------------------------------------------------|--------------------------------------------------------------|
| GET    | `/`       | Health | Landing endpoint; confirms the API is up & its env | `{"app": "XQuesty", "status": "running", "env": "dev"}`       |
| GET    | `/health` | Health | Machine-readable health check (for monitoring)     | `{"status": "ok"}`                                            |

Try them with the server running (`uvicorn app.main:app --reload`):

```bash
curl http://localhost:8000/
curl http://localhost:8000/health
```

These tiny endpoints have a real job: they let us (and later, monitoring tools
and deployment platforms) confirm the server is alive *before* any real features
exist. A `200` from `/health` means "the app booted and is serving."

---

## 9. Planned Endpoint Map

> **Planned for later sprints — NOT built yet.** This is the target API surface,
> grouped by resource router. Treat it as a roadmap, not a reference. Names and
> details may change as each sprint is designed.

| Router            | Example routes (planned)                                          | What it covers                                  |
|-------------------|------------------------------------------------------------------|-------------------------------------------------|
| `/auth/*`         | `POST /auth/register`, `POST /auth/login`, `POST /auth/refresh`, `GET /auth/me` | Accounts, login, tokens                 |
| `/candidate/*`    | `GET/PUT /candidate/me`, `POST /candidate/me/avatar`, `PUT /candidate/me/email`, `PUT /candidate/me/password`, `GET /candidate/recommended-jobs`, `GET /candidate/jobs/{id}` | Candidate profile, **self-service settings (avatar/email/password)**, recommended-jobs search, job details (Sprint 12) |
| `/recruiters/*`   | `GET /recruiters/{id}`, `PATCH /recruiters/{id}`                  | Recruiter profiles                              |
| `/companies/*`    | `GET /companies`, `POST /companies`, `GET /companies/{id}`        | Employer organisations                          |
| `/jobs/*`         | `GET /jobs`, `POST /jobs`, `GET /jobs/{id}`, `PATCH /jobs/{id}`   | Job postings                                    |
| `/applications/*` | `POST /applications`, `GET /applications/{id}`                    | Candidate applications to jobs                  |
| `/cv/*`           | `POST /cv/upload`, `GET /cv/{id}`                                 | CV upload, storage and parsing                  |
| `/matching/*`     | `GET /matching/jobs/{id}/candidates`                              | Intelligent candidate ↔ job matching            |
| `/interviews/*`   | `POST /interviews`, `GET /interviews/{id}`                        | Scheduling and tracking interviews              |
| `/notifications/*`| `GET /notifications`, `PATCH /notifications/{id}`                 | User notifications                              |
| `/admin/*`        | `GET /admin/users`, `DELETE /admin/users/{id}`                   | Administrative / back-office operations         |

Each row will become its own file under `app/routers/`, backed by services in
`app/services/` and schemas in `app/schemas/`, following the exact pattern from
Section 4.

---

## 10. Error Handling

When something goes wrong, the API must say so *clearly* and with the *right
status code*. FastAPI gives us a consistent error shape and a clean way to raise
errors.

### Raising errors with `HTTPException`

Inside a route or service, you signal an error by **raising** an
`HTTPException`:

```python
from fastapi import HTTPException, status

job = job_service.get_job(db, job_id)
if job is None:
    raise HTTPException(
        status_code=status.HTTP_404_NOT_FOUND,
        detail="Job not found",
    )
```

FastAPI catches this and turns it into an HTTP response with the status code you
chose. You never build the response by hand.

### The standard error shape

Every FastAPI error — whether you raised it or FastAPI generated it — comes back
as JSON with a single `detail` key:

```json
{ "detail": "Job not found" }
```

This consistency matters: the frontend can write **one** error-handling function
that reads `error.detail`, instead of guessing the shape per endpoint.

### 422 — automatic validation errors

If a request body fails Pydantic validation, FastAPI returns **`422
Unprocessable Entity` automatically**, *before your code runs*, with a detailed
`detail` array pinpointing each bad field:

```json
{
  "detail": [
    {
      "loc": ["body", "email"],
      "msg": "field required",
      "type": "missing"
    }
  ]
}
```

You don't write any of this. By declaring your schema, you get precise,
machine-readable validation errors for free. This is why "describe the shape
with Pydantic" is the most leveraged habit in FastAPI.

---

## 11. API Documentation

One of FastAPI's best features: **the documentation writes itself** from your
code. There is nothing to keep in sync, because the docs *are* generated from
the same paths, type hints, and Pydantic schemas your endpoints already use.

With the server running, open:

| URL                              | What it is                                                    |
|----------------------------------|---------------------------------------------------------------|
| `http://localhost:8000/docs`     | **Swagger UI** — interactive docs you can click and test.     |
| `http://localhost:8000/redoc`    | **ReDoc** — a clean, read-only reference layout.              |
| `http://localhost:8000/openapi.json` | The raw **OpenAPI** schema (machine-readable, JSON).      |

**How it works:** FastAPI inspects every path operation — its verb, path, tags,
parameters, request schema, and `response_model` — and emits an **OpenAPI**
document (`/openapi.json`). OpenAPI is the industry-standard format for
describing REST APIs. Swagger UI and ReDoc are just viewers that render that
document into a friendly page. Because they read it live, they can never be out
of date.

**Trying an endpoint in Swagger (`/docs`):**

1. Open `http://localhost:8000/docs`. You'll see endpoints grouped by **tag**
   (today, just the `Health` group with `/` and `/health`).
2. Click an endpoint to expand it, then click **"Try it out"**.
3. Fill in any parameters or request body (Swagger pre-fills an example from
   your schema), then click **"Execute"**.
4. Swagger sends a real request and shows you the exact `curl` command, the
   response body, and the status code.

This makes Swagger a built-in testing console — no Postman required for quick
checks. Once auth exists, you'll click the **"Authorize"** button to paste a
bearer token and then try protected routes the same way.

---

## 12. Glossary

- **REST** — *Representational State Transfer.* A set of conventions for web APIs:
  address resources by URL, act on them with HTTP verbs, return standard status
  codes.
- **Endpoint** — a single, callable address on the API: the pairing of a path and
  a verb, e.g. `GET /health`. Also called a *path operation* in FastAPI.
- **ASGI** — *Asynchronous Server Gateway Interface.* The Python standard that lets
  servers (like uvicorn) run async web apps (like FastAPI) and handle many
  requests concurrently. The async successor to WSGI.
- **Middleware** — code that wraps **every** request/response, handling
  cross-cutting concerns (logging, CORS, auth headers) before/after the route
  runs. XQuesty's CORS handler is middleware.
- **CORS** — *Cross-Origin Resource Sharing.* A browser security rule that blocks
  a page from calling a server on a different origin unless that server opts in.
  XQuesty allows `http://localhost:5173` (the frontend) so the React app can call
  the API on `:8000`.
- **Dependency injection** — supplying a function the resources it needs from the
  outside instead of having it create them. In FastAPI this is done with
  `Depends(...)` (e.g. `Depends(get_db)`).
- **JWT** — *JSON Web Token.* A signed, self-contained token carrying claims (user
  id, expiry). The server verifies its signature instead of storing session
  state.
- **Bearer token** — a token sent in the `Authorization: Bearer <token>` header;
  whoever holds it is treated as the authenticated user, so it must be kept
  secret.
- **Serialization** — converting in-memory objects (a SQLAlchemy model, a Pydantic
  schema) into a transmittable format, here **JSON**. `response_model` controls
  exactly which fields get serialized.
- **OpenAPI** — the standard, machine-readable format that describes a REST API's
  endpoints and schemas. FastAPI generates it at `/openapi.json`; Swagger UI and
  ReDoc render it.

---

## MVC Architecture (the API's place in MVC)

The FastAPI backend is the **Controller** plus the **Model** of XQuesty's
Model–View–Controller design (the **View** is the React frontend). See the full
picture in
[`PROJECT_ARCHITECTURE.md` → MVC Architecture](PROJECT_ARCHITECTURE.md#mvc-architecture).

| MVC layer | API building block | Example files |
|-----------|--------------------|---------------|
| **Controller** | Routers — receive the HTTP request, validate, delegate, respond | `app/routers/auth.py`, `app/main.py` |
| **Controller** | Services — the business logic routers delegate to | `app/services/auth_service.py` |
| **Controller** | Dependencies & security — guards, current-user, hashing, JWT | `app/core/deps.py`, `app/core/security.py` |
| **Model** | Pydantic schemas — request/response data shapes | `app/schemas/user.py`, `app/schemas/token.py` |
| **Model** | ORM models + DB session — stored data and access | `app/models/user.py`, `app/core/database.py` |

**The request lifecycle *is* MVC in motion.** When a request hits an endpoint:

1. the **Controller** (router) receives it and validates the body against a
   **Model** schema (`UserCreate`);
2. the router delegates to a **Controller** service that applies the rules;
3. the service reads/writes the **Model** (ORM `User` ↔ database);
4. the router returns a **Model** response schema (`UserOut`) — which the
   **View** (React) renders.

This is why routers stay thin: their only job is the Controller responsibility of
*coordinating*, never holding data (Model) or rendering UI (View).

---

*Sprint 0 status: only `GET /` and `GET /health` exist. Everything labelled
"planned" or "illustrative" above is a roadmap for upcoming sprints.*

## Recruiter Dashboard / Job Sharing / Applicants upgrade

New/changed endpoints (Sprints 6/7/10/11 upgrade):

- Recruiter: `GET/PUT /recruiter/me`, `POST /recruiter/me/avatar`,
  `PUT /recruiter/me/email`, `PUT /recruiter/me/password`,
  `GET /recruiter/candidates/{candidate_id}` (gated to candidates who applied to
  the recruiter's own jobs).
- Jobs: `GET /jobs/recruiter/me`, `PUT /jobs/{id}/disable|enable|archive`,
  `GET /jobs/{id}/applications` (enriched applicants + match score),
  `GET /jobs/{id}/matching`. Creating a job auto-creates its public link.
  `JobOfferOut` now carries `is_active`, `archived_at`, `public_slug`,
  `applicants_count`.
- Public: `PUT /jobs/{id}/public-link/regenerate`; anonymous apply is
  de-duplicated by email (409); disabled/archived jobs are 404 on the public link.

## Sprint 17 — Advanced Admin Control Center (all `require_role("admin")`)
- **Users (non-admin only):** `GET/POST /admin/users`, `GET/PUT/DELETE
  /admin/users/{id}`, `PUT /admin/users/{id}/status`, `PUT /admin/users/{id}/password`.
  `GET /admin/users` **excludes admins**; supports `?role=candidate|recruiter` and
  `?q=` (name/email/headline).
- **Admin users:** `GET/POST /admin/admin-users`, `PUT/DELETE
  /admin/admin-users/{id}`, `PUT /admin/admin-users/{id}/status` — cannot
  disable/delete self (400).
- **Own profile:** `GET/PUT /admin/me/profile`, `PUT /admin/me/password`,
  `POST /admin/me/avatar` (multipart → `/files/avatars/…`).
- **Jobs:** `GET /admin/jobs`, `GET/PUT/DELETE /admin/jobs/{id}`,
  `GET /admin/jobs/{id}/applications`, `…/matching`.
- **Companies:** `GET /admin/companies`, `GET/PUT/DELETE /admin/companies/{id}`,
  `GET /admin/companies/{id}/jobs|applications|matching`.
- **Matching:** `GET /admin/matching-records` (score/company/job/candidate/recruiter
  filters). **Applications:** `GET /admin/applications`.
- **API keys:** `GET/POST/PUT/DELETE /admin/settings/api-keys[...]` — stored
  Fernet-encrypted; only the masked `sk-****abcd` is ever returned.
