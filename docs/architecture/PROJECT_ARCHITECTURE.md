# XQuesty — Project Architecture

Welcome! This document is your map of the **XQuesty** codebase. It is written
for someone who is *learning* software engineering, so every time we introduce
a piece of jargon we will stop and explain what it means and — more importantly
— *why* it exists. If a term ever feels fuzzy, jump to the [Glossary](#11-glossary)
at the end; everything is defined there too.

Read this top to bottom once. After that, keep it open as a reference while you
work on each sprint.

---

## 1. What is XQuesty

**XQuesty is an intelligent recruitment platform.** In plain words: it is a
website that connects people looking for jobs with companies looking to hire,
and it uses smart matching to suggest who fits which job.

There are **two kinds of users**, and almost every feature exists to serve one
of them:

| User type      | What they want to do                                                                 |
| -------------- | ------------------------------------------------------------------------------------ |
| **Candidate**  | Create a profile, upload a CV (résumé), browse jobs, and apply to the ones they like. |
| **Recruiter**  | Belong to a company, publish job offers, manage incoming applications, and search the candidate pool. |

On top of those two roles, XQuesty layers some "intelligent" features that make
it more than a simple job board:

- **CV ⇄ Job matching** — the system reads a candidate's CV and a job's
  requirements and computes how well they fit, so recruiters don't have to read
  every résumé by hand.
- **Interview management** — scheduling and tracking interviews once an
  application looks promising.
- **Notifications** — telling users when something relevant happens (new
  application, status change, interview scheduled).
- **Admin** — a back-office area for platform operators to oversee everything.

### The problem it solves

Hiring is a *matching problem buried in paperwork*. A company posts one job and
receives hundreds of CVs in inconsistent formats. A candidate applies to dozens
of jobs and never hears back. Both sides waste enormous effort. XQuesty's bet is
that software can:

1. **Standardize** the data (structured profiles instead of free-form PDFs),
2. **Automate** the first pass of matching (ranking instead of manual reading),
   and
3. **Coordinate** the conversation that follows (applications → interviews →
   decisions, with notifications keeping everyone in the loop).

Keep these two users — Candidate and Recruiter — in your head. Every table in the
database, every API endpoint, and every screen in the frontend ultimately serves
one of them.

---

## 2. High-Level Architecture

Let's zoom all the way out. When a candidate clicks "Apply" in their browser,
data travels through several distinct programs before anything is saved. Here is
the whole journey on one diagram:

```
   ┌──────────────┐
   │   Browser    │   The user's Chrome/Firefox/Safari.
   │  (the user)  │   Runs JavaScript, shows pixels, captures clicks.
   └──────┬───────┘
          │  loads the app from, and talks to…
          │
          ▼
   ┌──────────────────────────┐
   │  React app (Vite)        │   The FRONTEND.
   │  http://localhost:5173   │   Renders the UI, holds screen state,
   └──────┬───────────────────┘   builds HTTP requests when data is needed.
          │
          │  HTTP request  (e.g. POST /applications  + JSON body + JWT token)
          │  ───────────────────────────────────────────────────────────►
          │  HTTP response (e.g. 201 Created + JSON)
          │  ◄───────────────────────────────────────────────────────────
          ▼
   ┌──────────────────────────┐
   │  FastAPI app (Uvicorn)   │   The BACKEND.
   │  http://localhost:8000   │   Validates input, enforces rules,
   │  Swagger UI at /docs     │   decides what is allowed, talks to the DB.
   └──────┬───────────────────┘
          │
          │  uses SQLAlchemy ORM  (Python objects ⇄ SQL statements)
          ▼
   ┌──────────────────────────┐
   │  SQLAlchemy 2.0 (ORM)     │  Translates Python objects into SQL and back.
   └──────┬───────────────────┘
          │
          │  PostgreSQL wire protocol over the network (TLS)
          ▼
   ┌──────────────────────────┐
   │  Supabase PostgreSQL      │  The DATABASE (cloud-hosted).
   │  (the source of truth)    │  Durably stores every row of data.
   └──────────────────────────┘
```

Walking each hop, and *why* it exists:

1. **Browser → React.** The browser first *downloads* the React application
   (HTML + JavaScript + CSS) from the Vite dev server on port `5173`. After that
   download, the React code runs *inside* the browser. From then on the browser
   is mostly drawing what React tells it to.

2. **React → FastAPI (HTTP).** React never talks to the database directly — it
   can't, and it shouldn't (a browser is a public, untrusted environment). When
   React needs data, it sends an **HTTP request** to the backend: a method
   (`GET`, `POST`, …), a path (`/jobs`, `/applications`), maybe a JSON body, and
   usually a **JWT** token proving who the user is. This boundary is the
   contract between two separately-running programs.

3. **FastAPI → SQLAlchemy.** FastAPI is the brain. It checks the request is
   well-formed, checks the user is allowed to do this, runs the business logic,
   and when it needs to read or write data it asks **SQLAlchemy**.

4. **SQLAlchemy → Postgres.** SQLAlchemy is an **ORM** (Object-Relational
   Mapper). Instead of you writing raw SQL strings, you work with Python objects
   (`Application(candidate_id=…, job_id=…)`) and SQLAlchemy generates the
   correct `INSERT`/`SELECT` SQL and sends it to Postgres.

5. **Supabase Postgres.** This is the **single source of truth**. It is a real
   PostgreSQL database hosted in the cloud by Supabase. Everything that must
   survive a server restart lives here.

> **Key idea:** these are *different processes*, often on different machines.
> The frontend and backend are two separate apps that only know about each
> other through HTTP. That separation is deliberate and is the backbone of the
> whole design.

---

## 3. The Three-Tier Mental Model

The diagram above is really an instance of a classic pattern called the
**three-tier architecture**. Almost every web application you will ever build
fits this shape, so it's worth naming the tiers explicitly:

```
┌─────────────────────────────────────────────────────────────┐
│  TIER 1 — PRESENTATION    "What the user sees and touches"     │
│  React + Vite, in the browser (localhost:5173)                │
│  Responsibility: UI, interaction, formatting. No business     │
│  rules it can be trusted with, no direct DB access.           │
└─────────────────────────────────────────────────────────────┘
                          │  HTTP / JSON
                          ▼
┌─────────────────────────────────────────────────────────────┐
│  TIER 2 — APPLICATION     "The rules and the decisions"       │
│  FastAPI (localhost:8000)                                     │
│  Responsibility: validate, authenticate, authorize, run       │
│  business logic, orchestrate the database. The trusted core.  │
└─────────────────────────────────────────────────────────────┘
                          │  SQL (via SQLAlchemy)
                          ▼
┌─────────────────────────────────────────────────────────────┐
│  TIER 3 — DATA            "The durable truth"                  │
│  Supabase PostgreSQL (cloud)                                  │
│  Responsibility: store data reliably, enforce relationships   │
│  and constraints, answer queries.                             │
└─────────────────────────────────────────────────────────────┘
```

Why split a program into three tiers at all? A few solid reasons:

- **Trust boundary.** The presentation tier runs on the user's own machine, so a
  malicious user can edit it freely. Therefore *nothing important can be enforced
  there*. The application tier is the first place we actually control, so that's
  where validation and permissions live. Never trust the client.
- **Separation of concerns.** Each tier has one job. UI people can iterate on
  React without touching SQL; database changes don't require rewriting buttons.
- **Independent scaling and reuse.** A mobile app could one day reuse the exact
  same FastAPI backend. The backend doesn't care *who* is calling it, only that
  the HTTP contract is respected.

In XQuesty, Tiers 1 and 2 live in the `frontend/` and `backend/` folders of the
monorepo respectively, and Tier 3 is the Supabase project in the cloud.

---

## 4. Backend Layered Architecture

Tier 2 (the FastAPI backend) is itself split into **internal layers**. This is
where you, as a backend developer, will spend most of your time, so we go slow
here.

The layers, from the outside (closest to HTTP) to the inside (closest to the
database):

```
HTTP request
    │
    ▼
┌──────────────────────────────────────────────────────────┐
│  ROUTERS  (the HTTP layer)                                 │
│  Define endpoints/paths. Read the request, hand off, and  │
│  shape the response. Know about HTTP; know nothing about   │
│  SQL.                                                       │
└───────────────┬───────────────────────────────────────────┘
                │ calls
                ▼
┌──────────────────────────────────────────────────────────┐
│  SERVICES  (the business-logic layer)                      │
│  The real rules live here. "Can this candidate apply?"     │
│  "Has she already applied?" Orchestrates models. Knows     │
│  nothing about HTTP.                                        │
└───────────────┬───────────────────────────────────────────┘
                │ uses
                ▼
┌──────────────────────────────────────────────────────────┐
│  MODELS  (the data layer — SQLAlchemy)                     │
│  Python classes mapped to database tables. One class ≈     │
│  one table. This is the *DB shape* of your data.           │
└──────────────────────────────────────────────────────────┘

   SCHEMAS (Pydantic) sit alongside the routers: they define the
   *API shape* of requests and responses — separate from MODELS.
```

Let's define each layer concretely.

### Routers — the HTTP layer

A **router** groups related **endpoints**. An endpoint is one (method + path)
pair, e.g. `POST /applications`. The router's job is narrow on purpose:

- receive the incoming request,
- let FastAPI **validate** the body against a Pydantic **schema**,
- pull out dependencies (the current user, a database session),
- call the right **service** function,
- return the result, which FastAPI serializes back to JSON.

Notice what is *not* here: no SQL, no "is this allowed" logic, no password
hashing. Routers are thin. If you ever find yourself writing a complicated `if`
inside a router, that logic probably belongs in a service.

### Services — the business-logic layer

A **service** contains the *rules*. It is plain Python — it does not import
FastAPI and does not know what HTTP is. It takes a database session and some
already-validated data, applies the domain rules ("a candidate may not apply to
the same job twice", "only the owning recruiter may close a job"), reads and
writes through models, and returns the result.

Keeping logic here means it is **testable without a web server** and
**reusable** (a background job or the admin panel can call the same service).

### Models — the data layer

A **model** is a SQLAlchemy class mapped to a database **table**. For example a
`User` model maps to a `users` table, with each attribute mapping to a column.
Models describe the *storage shape* of the data — including columns you would
never send to a browser, like `hashed_password`.

### Schemas — the API contract (a sibling, not a layer)

A **schema** is a **Pydantic** class describing what a request or response looks
like *over the wire*. Pydantic v2 validates incoming JSON ("email must be a
valid email, age must be an int ≥ 0") and serializes outgoing objects. Schemas
are kept *separate* from models — Section 5 is entirely about why.

### Request lifecycle walkthrough

Let's trace one concrete request: a recruiter publishes a new job via
`POST /jobs`.

```
1. HTTP arrives → Uvicorn (the ASGI server) hands it to FastAPI.

2. FastAPI matches the path to the jobs ROUTER's create_job endpoint.

3. Dependency injection kicks in:
     - the JSON body is parsed and validated against JobCreate (a SCHEMA);
       bad input ⇒ automatic 422 error, the service never runs.
     - get_current_user() runs, decodes the JWT, yields the User.
     - get_db() yields a SQLAlchemy session.

4. The router calls jobs_service.create_job(db, data=JobCreate, owner=User).

5. The SERVICE applies rules:
     - is this user actually a recruiter? if not ⇒ raise (→ 403).
     - build a Job MODEL instance, db.add(it), db.commit().

6. The service returns the saved Job model object.

7. The router declares response_model=JobOut (a SCHEMA). FastAPI filters the
   model through JobOut — only the fields JobOut lists are sent back.

8. FastAPI serializes JobOut to JSON, status 201, and Uvicorn writes the
   response back over HTTP to React.
```

Read that list again and notice the **direction of dependencies**: routers know
about services; services know about models; nobody downstream reaches back
upstream. This one-way flow is what keeps a large codebase understandable.

---

## 5. Why models vs schemas are separate

This is one of the most important ideas in the whole backend, and beginners
almost always want to merge the two ("why have two `User` classes?"). Resist
that urge. Here's the concrete reason.

A **model** is the *database* shape. A **schema** is the *API* shape. They
overlap a lot, but they are **not** the same, and the differences are exactly
the dangerous parts.

Consider the `User` model. In the database it must store a hashed password,
otherwise login could never work:

```python
# models/user.py  — the DATABASE shape (SQLAlchemy)
class User(Base):
    __tablename__ = "users"
    id              = mapped_column(Integer, primary_key=True)
    email           = mapped_column(String, unique=True)
    hashed_password = mapped_column(String)   # ⚠ secret! never leaves the server
    role            = mapped_column(String)
    is_active       = mapped_column(Boolean, default=True)
```

Now the API responses. We want to *return* a user (e.g. after registration), but
we must **never** send `hashed_password` to the browser:

```python
# schemas/user.py  — the API shapes (Pydantic)
class UserCreate(BaseModel):       # what the client SENDS to register
    email: EmailStr
    password: str                  # plain password IN, gets hashed in the service

class UserOut(BaseModel):          # what the server SENDS back
    id: int
    email: EmailStr
    role: str
    # notice: NO password field at all — it physically cannot leak.
```

Why this matters, made explicit:

| Concern                | If model == schema (merged)                              | With them separate                                |
| ---------------------- | -------------------------------------------------------- | ------------------------------------------------- |
| **Leaking secrets**    | `hashed_password` could be serialized into a response.   | `UserOut` simply has no such field. Safe by design. |
| **Input vs output differ** | Clients send a *plain* password; the DB stores a *hash*. One class can't be both correctly. | `UserCreate` (plain in) and `UserOut` (no password out) each fit their job. |
| **Internal columns**   | `is_active`, internal flags, timestamps get exposed.     | You expose only what you list in the schema.       |
| **Validation rules**   | DB cares about types; API cares about formats (valid email, password length). | Pydantic schemas hold API-level validation; models hold DB constraints. |
| **Evolving safely**    | Changing a column changes your public API by accident.   | DB and API evolve independently.                   |

> **The rule to memorize:** *never return a SQLAlchemy model directly.* Always
> pass it through a Pydantic response schema. The schema is a deliberate filter
> that decides what the outside world is allowed to see. Treat the boundary
> between "inside the server" and "out on the network" as sacred.

---

## 6. Technology Choices and Why

Every tool here was picked on purpose. Knowing *why* helps you use each one well
and recognize when a different tool would be appropriate.

| Technology          | Role                                              | Why it was chosen                                                                                   |
| ------------------- | ------------------------------------------------- | --------------------------------------------------------------------------------------------------- |
| **Python 3.12**     | Backend language                                  | Readable, huge ecosystem, excellent for the AI/CV-parsing work coming in later sprints.             |
| **FastAPI**         | Web framework (defines the API)                   | Async-first, automatic request validation via type hints, and *free* interactive docs at `/docs`.  |
| **Uvicorn**         | ASGI server (runs FastAPI)                         | A FastAPI app is just code; Uvicorn is the program that actually listens on port 8000 and speaks HTTP. |
| **SQLAlchemy 2.0**  | ORM (Python objects ⇄ SQL)                         | Lets us work in Python objects instead of hand-writing SQL; the 2.0 style is modern and typed.      |
| **Alembic**         | Database migrations                               | Versions the database schema in code, so every developer's DB stays in sync. (See Glossary.)        |
| **Pydantic v2**     | Data validation & serialization (schemas)         | Turns "validate this JSON" into a one-line class; v2 is very fast (Rust core).                       |
| **pydantic-settings** | Configuration from `.env`                        | Reads environment variables into one typed `Settings` object — config in one obvious place.         |
| **JWT (access+refresh)** | Authentication tokens                        | Stateless tokens let the server verify *who* you are on every request without a server-side session store. Added in Sprint 1. |
| **passlib + bcrypt** | Password hashing                                 | We must never store raw passwords. bcrypt is a slow, salted hash designed to resist cracking.       |
| **PostgreSQL (Supabase)** | Relational database                          | Mature, reliable, strong relational guarantees. Supabase hosts it in the cloud so we don't run a server. |
| **React**           | Frontend UI library                               | Component model makes complex UIs manageable; the dominant choice with a large ecosystem.           |
| **Vite**            | Frontend build tool & dev server                  | Near-instant startup and hot reload during development on `localhost:5173`.                          |
| **xhtml2pdf**       | Docs → PDF generation                             | A pure-Python way to turn our Markdown-derived HTML into a PDF per sprint, no external binaries.     |
| **Google Stitch (MCP)** | UI design source for every frontend sprint    | Generates high-fidelity, brand-consistent screens (desktop/tablet/mobile) from text prompts, each with a downloadable PNG + HTML, which we translate into React. Validated end-to-end on 2026-06-20 (see `STITCH_INTEGRATION.md`). |

A subtle but important distinction: **FastAPI is not a server.** FastAPI is a
*framework* — a library of code that defines your routes. **Uvicorn** is the
**ASGI server** that loads your FastAPI app and actually opens the network
socket on port 8000. (ASGI is defined in the Glossary.)

---

## 7. Authentication Overview

> Authentication is implemented in **Sprint 1**. This section is the conceptual
> model so the idea is clear before you touch the code.

**Authentication** answers "*who are you?*" (**Authorization** — a separate
question — answers "*are you allowed to do this?*"). XQuesty authenticates with
**JWTs**: JSON Web Tokens.

A **JWT** is a signed string the server hands to the client after a successful
login. It carries a small payload (e.g. the user id and role) and a
cryptographic **signature**. The signature lets the server later verify the
token was issued by *itself* and hasn't been tampered with — without storing any
session in the database. That property is called *stateless* auth.

XQuesty uses **two** tokens, and understanding the split is the whole point:

| Token             | Lifetime              | Purpose                                                              | Where it's used                                  |
| ----------------- | --------------------- | ------------------------------------------------------------------- | ------------------------------------------------ |
| **Access token**  | *Short* (minutes)     | Proves identity on each API call.                                   | Sent on **every** request to a protected endpoint. |
| **Refresh token** | *Long* (days/weeks)   | Used only to obtain a **new** access token when the old one expires. | Sent **only** to the "refresh" endpoint.          |

Why two tokens instead of one long-lived one?

- The access token is sent constantly, so it is the most *exposed* — if it
  leaks, you want it to expire **soon**. Hence: short-lived.
- But forcing the user to log in every few minutes is awful UX. The refresh
  token solves that: it lives longer, is sent rarely (only to refresh), and so
  is far less exposed. It quietly mints fresh access tokens in the background.

Conceptual flow:

```
  ┌────────┐   POST /login (email + password)        ┌─────────┐
  │ Client │ ───────────────────────────────────────►│ Backend │
  │(React) │                                          │         │
  │        │ ◄─── access token + refresh token ───────│ verifies password
  └───┬────┘                                          └────┬────┘
      │                                                    │
      │  GET /me   (Authorization: Bearer <access token>)  │
      │ ──────────────────────────────────────────────────►  validates signature,
      │ ◄──────────────────── 200 + your data ─────────────  reads user id from token
      │
      │   …time passes, access token EXPIRES…
      │
      │  POST /refresh   (refresh token)                   │
      │ ──────────────────────────────────────────────────►  validates refresh token,
      │ ◄──────────────────── brand-new access token ──────  issues a fresh access token
```

On the way *in*, passwords are protected too: at registration the plain password
is hashed with **bcrypt** (via passlib) and only the hash is stored. At login,
the submitted password is hashed and compared to the stored hash — the server
never keeps the original password and could not reveal it even if asked.

---

## 8. Data Flow Example — a Candidate Applies to a Job

Let's tie *every* layer together with a single concrete story:
**Amina, a candidate, applies to a "Backend Developer" job.** Follow the data.

```
 BROWSER          REACT (5173)        FASTAPI (8000)                 SUPABASE
   │                 │                     │                            │
   │ click "Apply"   │                     │                            │
   ├────────────────►│                     │                            │
   │                 │ POST /applications  │                            │
   │                 │ body {job_id: 42}   │                            │
   │                 │ + Bearer <access>   │                            │
   │                 ├────────────────────►│                            │
   │                 │                     │ ① validate JWT → who is it? │
   │                 │                     │ ② validate body (schema)    │
   │                 │                     │ ③ service: rules check      │
   │                 │                     │     already applied? ──────►│ SELECT
   │                 │                     │                  ◄──────────┤ (no row)
   │                 │                     │ ④ create Application model  │
   │                 │                     │     db.add + commit ───────►│ INSERT
   │                 │                     │                  ◄──────────┤ saved (id=999)
   │                 │                     │ ⑤ filter through ApplicationOut
   │                 │ 201 + JSON {id:999} │                            │
   │                 │◄────────────────────┤                            │
   │ show "Applied!" │                     │                            │
   │◄────────────────┤                     │                            │
```

Step by step, naming the layer responsible at each point:

1. **Presentation (React).** Amina clicks "Apply". React builds an HTTP request:
   `POST /applications`, body `{ "job_id": 42 }`, and attaches her **access
   token** in the `Authorization: Bearer …` header so the server knows it's her.

2. **Router (HTTP layer).** FastAPI routes this to the applications router's
   create endpoint. **Dependency injection** resolves: `get_current_user`
   decodes the JWT into Amina's `User`, `get_db` provides a database session,
   and the body is validated against the `ApplicationCreate` **schema**. If
   `job_id` were missing or non-numeric, FastAPI returns **422** here and the
   service is never even called.

3. **Service (business logic).** The router calls
   `applications_service.create(db, candidate=Amina, data=…)`. The service
   enforces the *rules*:
   - Is Amina a candidate (not a recruiter)? Otherwise → `403`.
   - Does job 42 exist and is it still open? If closed → `409`/`404`.
   - Has she already applied to job 42? It runs a `SELECT` through the model; if
     a row exists → reject with a clear error (no duplicate applications).

4. **Model (data layer).** All clear, so the service constructs an
   `Application` SQLAlchemy **model** (`candidate_id = Amina.id`, `job_id = 42`,
   `status = "submitted"`), calls `db.add(...)` then `db.commit()`. SQLAlchemy
   emits an `INSERT`; **Supabase Postgres** durably stores the new row and
   assigns it `id = 999`. This is the moment the application truly *exists*.

5. **Back out through schemas.** The service returns the saved model. The router
   declares `response_model = ApplicationOut`, so FastAPI **filters** the model
   through that schema — only the safe, public fields are serialized to JSON.
   The response (`201 Created`, `{ "id": 999, "status": "submitted", … }`)
   travels back over HTTP. React reads it and shows "Applied!". Amina sees a
   confirmation — and behind the scenes, a later sprint's **notification**
   feature could now alert the recruiter.

Notice how each layer did *only its own job*: React knew nothing about SQL, the
service knew nothing about HTTP status codes' transport, and the model knew
nothing about who was allowed to apply. That discipline is what makes the
codebase scale without becoming spaghetti.

---

## 9. Sprint Roadmap

XQuesty is built **incrementally**, one sprint at a time. A **sprint** is a short,
focused chunk of work that delivers one coherent slice of the product. Early
sprints build the foundation; later sprints stack features on top. Each sprint
also produces a generated **PDF** of its documentation (see Section 10).

| Sprint | Name                    | What it delivers                                                                 |
| -----: | ----------------------- | -------------------------------------------------------------------------------- |
| **0**  | Foundation              | Project skeleton: monorepo layout, FastAPI app, `.venv`, config, "hello" health. |
| **1**  | Database + Auth         | Supabase connection, SQLAlchemy + Alembic, User model, JWT access+refresh login. |
| **2**  | Candidate               | Candidate profiles: create/read/update a candidate's own information.            |
| **3**  | Recruiter               | Recruiter accounts and profiles.                                                 |
| **4**  | Company                 | Companies that recruiters belong to.                                             |
| **5**  | Job Offers              | Recruiters publish, edit, and close job offers.                                  |
| **6**  | Applications            | Candidates apply to jobs; recruiters view applications (the Section 8 flow).     |
| **7**  | CV Parsing              | Read an uploaded CV file and extract structured data (skills, experience).       |
| **8**  | AI Matching Engine      | Score CV ⇄ job fit so recruiters get ranked candidates.                          |
| **9**  | Public Job Links        | Shareable public URLs for individual job offers.                                 |
| **10** | Recruiter Dashboard     | A consolidated view of a recruiter's jobs, applicants, and metrics.              |
| **11** | Candidate Dashboard     | A consolidated view of a candidate's applications and status.                    |
| **12** | Interview Management     | Schedule and track interviews for promising applications.                        |
| **13** | Notifications           | Notify users of relevant events (new application, status change, interview).     |
| **14** | Admin Panel             | Back-office for platform operators to oversee users and content.                 |
| **15** | Testing & Deployment    | Automated tests and getting the platform deployed.                               |

Read this table as a dependency chain: you cannot do **Applications (6)** without
**Job Offers (5)**, which need a **Company (4)** and a **Recruiter (3)**, all of
which sit on the **Database + Auth (1)** foundation. Build bottom-up.

> The Candidate Dashboard sprint later gained a **self-service upgrade**
> (Sprint 12 in the implemented numbering): a top-right profile dropdown, a
> Settings page (profile / account / security), real avatar **uploads** with
> gender-based fallbacks, email/password change (bcrypt), and a searchable
> Recommended Jobs list + candidate Job Details page. See
> `docs/sprints/sprint-12-candidate-dashboard/`.

---

## 10. Project Conventions and Rules

These conventions are deliberate constraints. Constraints keep a learning project
focused and prevent it from drowning in tooling complexity.

### Repository layout (monorepo)

A **monorepo** is one repository holding several related parts. XQuesty has three
top-level parts:

```
xquesty/
├── backend/    ← FastAPI app (Python 3.12 in a .venv)
│   ├── routers/    HTTP endpoints
│   ├── services/   business logic
│   ├── models/     SQLAlchemy tables
│   ├── schemas/    Pydantic request/response shapes
│   └── alembic/    database migrations
├── frontend/   ← React + Vite app
└── docs/        ← Markdown documentation (you are here) + generated PDFs
```

### The hard "no" list (and why)

| Rule              | Why                                                                                          |
| ----------------- | -------------------------------------------------------------------------------------------- |
| **No Django**     | The backend is **FastAPI**. (It was migrated off Django in Sprint 0.) Don't reintroduce Django patterns. |
| **No Docker**     | We develop directly on Windows to keep the toolchain simple while learning. No containers.   |
| **No AWS**        | No cloud infra to manage; the only cloud dependency is Supabase for the database.            |
| **No Node backend** | Node powers the *frontend build only* (Vite). All server logic is Python. The backend is never JavaScript. |

### Localhost-first development (on Windows)

Everything runs on your own machine during development:

- Backend at **`http://localhost:8000`** (Swagger UI at **`/docs`**), run with
  Uvicorn inside the Python **`.venv`** virtual environment.
- Frontend at **`http://localhost:5173`** (Vite dev server).
- Database is the one remote piece: **Supabase** in the cloud.

Because the browser loads the app from `5173` but the API lives on `8000`, those
are *different origins*, so the backend must enable **CORS** (see Glossary) to
permit the frontend to call it.

### Configuration: one Settings singleton

All configuration is read from a single **`.env`** file via **pydantic-settings**
into one `Settings` object (a *singleton* — created once, imported everywhere).
No secrets are hard-coded; no config is scattered. One obvious place to look.

#### The Supabase two-URL pattern

Supabase gives you two connection strings, and XQuesty uses **both** — for
different jobs:

| Setting        | Port   | Connection type      | Used by                                  |
| -------------- | ------ | -------------------- | ---------------------------------------- |
| `DATABASE_URL` | `6543` | Transaction *pooler* | The **running app** (many short queries). |
| `DIRECT_URL`   | `5432` | *Direct* connection  | **Alembic migrations** (schema changes).  |

Why two? The running app makes lots of brief connections, so it uses the
**pooler** (port 6543), which efficiently shares a small set of real
connections. **Alembic**, however, alters the schema and needs a stable,
*direct* connection (port 5432) — pooled connections can't reliably run the
session-level operations migrations sometimes need. Getting this wrong is a
classic gotcha: migrations fail mysteriously when pointed at the pooler.

### Documentation: Markdown-first

Documentation is **Markdown-first**: the `.md` files in `docs/` are the **source
of truth**. From them, a small **Python script using `xhtml2pdf`** generates a
**PDF per sprint** for sharing/archiving. You edit Markdown; PDFs are generated
artifacts — never hand-edit a PDF.

---

## 11. Glossary

Definitions you can return to anytime. Each is phrased for a beginner.

- **API (Application Programming Interface).** A defined set of operations one
  program exposes for another to call. XQuesty's backend exposes an HTTP API
  (endpoints like `POST /applications`) that the React frontend calls.

- **Endpoint.** One callable operation of an API, identified by an HTTP method +
  path, e.g. `GET /jobs/42`. Calling it triggers specific server code.

- **ORM (Object-Relational Mapper).** A library that maps database *rows* to
  programming-language *objects* and back, so you write Python instead of raw
  SQL. SQLAlchemy is XQuesty's ORM.

- **Migration.** A versioned, scripted change to the database *schema* (adding a
  table, a column, etc.). Alembic stores these as ordered files so every
  developer's database can be brought to the same structure by replaying them —
  like version control for your database shape.

- **ASGI (Asynchronous Server Gateway Interface).** The standard "plug" between a
  Python async web app and the server that runs it. FastAPI speaks ASGI; Uvicorn
  is the ASGI **server** that actually listens on the network and feeds requests
  to FastAPI. (Its older synchronous cousin is WSGI.)

- **JWT (JSON Web Token).** A compact, cryptographically *signed* token the
  server issues after login. It carries a small payload (like the user id) and a
  signature proving the server made it and it wasn't altered — letting the server
  verify identity on each request *without* storing a session.

- **CORS (Cross-Origin Resource Sharing).** A browser security rule: by default
  a page from one origin (e.g. `localhost:5173`) may **not** call an API at a
  different origin (e.g. `localhost:8000`). CORS is the server explicitly opting
  in — "yes, that origin may call me." XQuesty's backend enables it for the
  frontend.

- **Schema (Pydantic).** A class describing the *API* shape of data — what a
  request body or response looks like over the wire — and validating it.
  Separate from a model. Example: `UserOut` deliberately omits the password.

- **Model (SQLAlchemy).** A class mapped to a database *table*, describing the
  *storage* shape of data (including secret columns like `hashed_password`).
  Separate from a schema.

- **Dependency Injection (DI).** A pattern where a function *declares* what it
  needs (a database session, the current user) and the framework *provides*
  those automatically when calling it — instead of the function building them
  itself. In FastAPI you declare a parameter with `Depends(get_db)` and FastAPI
  injects the result. This keeps endpoints clean and makes them easy to test by
  swapping the provided dependency.

---

## MVC Architecture

XQuesty is organized and documented around the **Model–View–Controller (MVC)**
pattern. MVC splits an application into three responsibilities so each part has
one clear job:

- **Model** — *the data*: what information exists, how it is shaped, validated,
  and stored.
- **View** — *what the user sees*: the screens, pages, and components.
- **Controller** — *the coordinator*: receives a request/event, applies logic,
  talks to the Model, and decides what the user gets back.

XQuesty is a **FastAPI + React** application, so MVC spans two codebases. The
View is the React frontend; the Controller exists on both sides (FastAPI request
layer **and** React control logic); the Model is the data layer on both sides.

### Backend MVC mapping (FastAPI)

| Layer | What it is | Files |
|-------|------------|-------|
| **Model** | SQLAlchemy ORM models, Pydantic schemas, Alembic migrations, DB session/config | `app/models/`, `app/schemas/`, `alembic/versions/`, `app/core/database.py`, `app/core/config.py` |
| **Controller** | FastAPI routers, services, dependencies, security/request logic, app entry | `app/routers/`, `app/services/`, `app/core/deps.py`, `app/core/security.py`, `app/main.py` |
| **View** | *(none on the backend)* — the View is the React app | `frontend/src/...` |

### Frontend MVC mapping (React)

| Layer | What it is | Files |
|-------|------------|-------|
| **Model** | Frontend services / API clients, context/state, token (localStorage) storage | `src/services/`, `src/context/AuthContext.jsx`, `tokenStore` in `authApi.js`, `src/data/landingContent.js` |
| **View** | Pages, UI components, layouts, forms | `src/pages/`, `src/components/` |
| **Controller** | Event/submit handlers, hooks, navigation logic, protected-route logic | page `onSubmit`/`onClick` handlers, `src/components/RequireAuth.jsx`, `src/App.jsx` routing |

### Why these classifications

- **Models hold data, not behavior toward the outside world.** An ORM model and a
  Pydantic schema both *describe data*; a React Context store and an API client
  both *hold/fetch data*. None of them render UI or handle HTTP routing.
- **Controllers coordinate, they don't own data or render UI.** A FastAPI router
  receives the request, validates with a schema, and delegates to a service; a
  React submit handler captures the event, calls the Model, and navigates. The
  `RequireAuth` guard and the route table are navigation Controllers.
- **Views present.** A React page/component renders what the user sees and reads
  from the Model. In React, a View component commonly contains its own small
  Controller handler (e.g. `onSubmit`) — that is idiomatic and we label it
  accordingly rather than splitting the file.

### One request, end to end

```
VIEW (React page)  --submit handler (Controller)-->  MODEL (authApi/AuthContext)
        |                                                     |
        |                                              HTTP request
        v                                                     v
   re-render  <---- View shows result        CONTROLLER (FastAPI router)
        ^                                                     |
        |                                          delegates to service (logic)
        |                                                     v
        +------------- response (Model schema) ----- MODEL (ORM <-> database)
```

### Where MVC is documented per sprint

Every sprint folder contains an **`MVC_MAPPING.md`** that classifies each file in
that sprint as Model, View, or Controller, with the reason, purpose, key code,
and an MVC flow diagram:

- [`../sprints/sprint-00-architecture/MVC_MAPPING.md`](../sprints/sprint-00-architecture/MVC_MAPPING.md)
- [`../sprints/sprint-01-landing-page/MVC_MAPPING.md`](../sprints/sprint-01-landing-page/MVC_MAPPING.md)
- [`../sprints/sprint-02-authentication/MVC_MAPPING.md`](../sprints/sprint-02-authentication/MVC_MAPPING.md)

Source files also carry an `MVC ROLE:` note in their header comment so the layer
is visible while reading the code.

### Where the View comes from: Google Stitch

The **View** layer (React pages/components) is not designed ad-hoc. Every
frontend sprint first designs its screens in **Google Stitch** (via MCP), reviews
them, and only then implements them in React + Tailwind v4. Stitch is the
*design source of truth* for the View; the generated screenshot (PNG) and HTML
exports are archived per sprint and documented in each sprint's
`STITCH_DESIGN.md` chapter, which also explains how the React implementation maps
back to the Stitch design. The integration (timeout configuration, validated
proof, and the standing workflow) is documented in
[`STITCH_INTEGRATION.md`](./STITCH_INTEGRATION.md).

---

*This document is the architectural map for XQuesty. As you complete each
sprint, return here — the layers, the trust boundaries, and the model-vs-schema
discipline described above stay constant even as features pile up.*

## Recruiter Dashboard / Job Sharing / Applicants upgrade

A cross-sprint upgrade (Sprints 6/7/10/11) improved the recruiter experience:
profile dropdown + settings page + avatar upload; auto public link on job create
with copy/regenerate; disable/enable/archive jobs; enriched applicants with live
matching scores; a privacy-gated candidate-details view; and a role-aware public
apply flow (guest -> auth with return URL; candidate -> one-click; recruiter/admin
-> blocked). Backend frozen after a green checkpoint (`check_upgrade_api.py`
59/59 + all prior suites). Ignore the stale server on port 8125; use a fresh one.

## Sprint 17 — Advanced Admin Control Center
The admin panel became a full control center. New backend routers (all admin-only):
`admin_users` (users — **admins excluded** — + separate `admin-users`),
`admin_settings` (own profile + avatar + `api-keys`), `admin_jobs`,
`admin_companies`, `admin_matching`, `admin_applications`; services mirror them
(`admin_user_service`, `admin_admin_user_service`, `admin_profile_service`,
`admin_job_service`, `admin_company_service`, `admin_matching_service`,
`api_key_service`) plus `core/crypto.py` (Fernet). Frontend adds `AdminShell`,
`AdminSettingsLayout`, `ProfileDropdown`, `AvatarUpload`, role/gender fallback
avatars (`utils/avatars.js`) and 11 admin pages under `pages/admin/`. New tables
`admin_profiles`, `api_keys` (+ `users.disabled_at/disabled_reason`); migration
`57d9ab212763`. Tests: `check_admin_cc_api.py` 47/47; full suite 272/272.
