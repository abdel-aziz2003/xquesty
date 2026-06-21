# XQuesty — Database Architecture

> **Status: forward-looking design document.**
> The "Planned Data Model" section below is a **blueprint** for tables we will
> create across later sprints. Read those parts as *"the schema we are going to
> build"*, not *"the schema that currently exists"*.
>
> **Update (Sprint 2):** the first real table — `users` — now exists. It was
> created by the Alembic migration `adedd0d2c7e9_create_users_table` and lives in
> the project's **Supabase PostgreSQL** database.

> ## ⚠️ Database source of truth (read this first)
>
> **The running application uses Supabase PostgreSQL — always.** There is exactly
> one application database, and it is Postgres on Supabase.
>
> - The FastAPI app builds its engine from `settings.DATABASE_URL` (the Supabase
>   **transaction pooler**, port `6543`). See `app/core/database.py`.
> - **Alembic** migrations run against `settings.DIRECT_URL` (the Supabase
>   **direct/session** connection, port `5432`). See `alembic/env.py`.
> - `run-all.bat` / `run-backend.bat` start this same FastAPI app, so they use
>   **Supabase PostgreSQL** too.
> - **SQLite is NOT the application database.** It is permitted only as an
>   optional, throwaway engine for *isolated unit tests* (an in-memory DB created
>   inside a test, never the dev/prod data). No part of the running app reads or
>   writes SQLite.
>
> You can confirm both Supabase connections at any time with
> `backend/.venv/Scripts/python.exe check_db.py` — it should print `[ OK ]` for
> both `DATABASE_URL` (`:6543`) and `DIRECT_URL` (`:5432`).

This document teaches the database layer of XQuesty, an intelligent recruitment
platform. It is written for a student. Every term is defined, every decision is
justified, and we always explain the **why** before the **how**. By the end you
should understand:

- why we chose **Supabase PostgreSQL**,
- what an **ORM** (SQLAlchemy) buys us over hand-written SQL,
- how the app actually opens, uses, and closes database connections,
- the **two-URL** connection pattern that trips up almost everyone on Supabase,
- what **Alembic migrations** are and why they use a *different* connection,
- the **planned entities**, their columns, and how they relate,
- the indexing, constraint, and naming conventions we will follow.

---

## 1. Why Supabase PostgreSQL

### What is PostgreSQL?

**PostgreSQL** (often "Postgres") is a free, open-source **relational database**.
"Relational" means data lives in **tables** (rows and columns), tables can
reference each other, and you query them with **SQL** (Structured Query
Language). Postgres is known for being correct, standards-compliant, and feature
rich: it supports transactions, constraints, JSON columns, full-text search, and
much more.

### What is Supabase, and what does "managed" mean?

**Supabase** is a cloud platform built *around* a real PostgreSQL database. When
we say Supabase is **managed Postgres**, we mean Supabase runs and babysits the
database server *for us*. We do not rent a bare Linux box and install Postgres
by hand. Instead we get a ready-to-use database plus a set of operational
chores done on our behalf.

| We get for free (operationally) | Why it matters to a small team |
|---|---|
| Provisioned Postgres instance | No server setup, no OS patching |
| Automatic backups | We can recover from mistakes/data loss |
| Built-in **connection pooler** (PgBouncer) | Handles thousands of short web connections efficiently (see §4) |
| Dashboard + SQL editor | Inspect data without writing a client |
| Auth, storage, auto-generated REST/Realtime APIs | Optional extras we *may* use later |
| TLS-encrypted connections | Traffic to the DB is encrypted by default |

### Why this choice for XQuesty

- **It is still plain Postgres.** We are not locked into a weird proprietary
  database. Our SQLAlchemy models and Alembic migrations would work against any
  PostgreSQL server. Supabase is "Postgres with a nice cloud wrapper."
- **It removes operational burden** so a learning team can focus on application
  code, not on database administration.
- **The pooler** (explained in §4) is exactly what a web API needs: many short
  HTTP requests, each wanting a quick database conversation.

> **Key takeaway:** Supabase = real PostgreSQL + cloud convenience. Skills you
> learn here transfer to any Postgres database anywhere.

---

## 2. ORM vs Raw SQL

### What is an ORM?

**ORM** stands for **Object-Relational Mapper**. It is a library that maps
**database rows** to **Python objects** and back. Instead of writing SQL strings
and manually converting result rows into dictionaries, you work with normal
Python classes and attributes; the ORM generates the SQL for you.

XQuesty uses **SQLAlchemy 2.0** as its ORM. Every table will be represented by a
Python class that inherits from a shared `Base` (more on `Base` in §3).

### A tiny before/after

**Before — raw SQL** (using a low-level driver):

```python
# You write the SQL by hand and convert rows yourself.
cur.execute(
    "INSERT INTO users (email, password_hash, role) VALUES (%s, %s, %s) RETURNING id",
    (email, password_hash, "candidate"),
)
new_id = cur.fetchone()[0]
conn.commit()
```

**After — SQLAlchemy ORM**:

```python
# You work with Python objects; SQLAlchemy writes the SQL.
user = User(email=email, password_hash=password_hash, role="candidate")
db.add(user)
db.commit()
db.refresh(user)   # now user.id is populated
```

### What the ORM buys us

| Benefit | Explanation |
|---|---|
| **Less boilerplate** | No string-building, no manual row→object conversion. |
| **Type safety & autocomplete** | `user.email` is a real attribute the editor knows about. |
| **Safety from SQL injection** | Values are bound as parameters, never string-concatenated. |
| **Database portability** | The same models *could* target another engine (e.g. an in-memory SQLite **for isolated tests only**). The real app always runs on Supabase Postgres. |
| **Relationships as attributes** | `job.applications` traverses a foreign key for you. |
| **Migrations** | Alembic can read the models and generate schema changes (see §5). |

### When raw SQL is still fine

An ORM is a convenience, not a religion. For a gnarly analytics query or a bulk
operation, SQLAlchemy lets you drop down to raw SQL with `text("SELECT ...")`.
The point is that the ORM is the **default** because it makes the common 95% of
data access safer and shorter.

> **Key takeaway:** the ORM turns "tables and SQL" into "Python classes and
> objects" so we write less code and make fewer mistakes — while still leaving
> a door open to raw SQL when we truly need it.

---

## 3. The Connection Layer (engine, SessionLocal, Base, get_db)

All database wiring lives in **one** file: `backend/app/core/database.py`.
Centralizing it means there is a single place to configure pooling, a single
`Base` for all models, and a single dependency every endpoint reuses.

```python
from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base, sessionmaker
from app.core.config import settings

# 1) The engine: a managed POOL of real connections to Supabase Postgres.
engine = create_engine(
    settings.DATABASE_URL,   # the transaction-pooler URL (see §4)
    pool_pre_ping=True,      # health-check a connection before handing it out
    future=True,             # SQLAlchemy 2.0 behavior
)

# 2) SessionLocal: a FACTORY that creates short-lived sessions.
SessionLocal = sessionmaker(
    bind=engine,
    autoflush=False,
    autocommit=False,
    future=True,
)

# 3) Base: the parent class every ORM model inherits from.
Base = declarative_base()

# 4) get_db: a FastAPI dependency that lends a session and always closes it.
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
```

### The four pieces, explained

**`engine`** — The engine is *not* a single connection. It owns a **pool** of
real TCP connections to Postgres and hands them out on demand. Opening a brand
new database connection is relatively expensive (DNS, TCP handshake, TLS,
authentication), so reusing a pool of warm connections is much faster.

**`pool_pre_ping=True`** — Pooled connections can silently die: the network
blips, or — crucially for us — Supabase's pooler **drops idle connections**.
Without pre-ping, the next request might grab a dead connection and fail with a
confusing error. With `pool_pre_ping=True`, SQLAlchemy sends a cheap "are you
alive?" query *before* lending the connection; if it is dead, the engine quietly
discards it and gives you a fresh one. This single flag prevents a whole class
of intermittent "server closed the connection unexpectedly" bugs.

**`SessionLocal`** — A **session** is your *conversation* with the database for
one unit of work (typically one HTTP request). It tracks the objects you have
loaded or changed and flushes them as SQL at commit time. `SessionLocal` is a
factory: call `SessionLocal()` to get a fresh session. We set
`autocommit=False` so nothing is written until *we* call `commit()` — giving us
explicit transaction control (all-or-nothing writes).

**`Base`** — Every model class (`User`, `Job`, `Application`, …) will inherit
from this `Base`. SQLAlchemy uses `Base`'s registry to know about *all* tables,
which is what lets Alembic autogenerate migrations from the models (§5).

### The `yield` / `finally` pattern in `get_db`

`get_db` is a **FastAPI dependency**. An endpoint declares it like this:

```python
@router.get("/jobs")
def list_jobs(db: Session = Depends(get_db)):
    return db.query(Job).all()
```

Here is the lifecycle, step by step:

1. A request arrives. FastAPI calls `get_db()`.
2. `get_db` creates a session and **`yield`s** it. The endpoint runs with that
   session as `db`.
3. The endpoint returns (or raises an error).
4. Control comes back into `get_db`, and the **`finally`** block runs
   `db.close()`.

The `finally` is the important part: it runs **even if the endpoint raised an
exception**. That guarantees the connection is returned to the pool every time,
so we never **leak** connections. A leaked connection is one that is never
returned to the pool — leak enough of them and the pool is exhausted and the app
hangs. The `yield`/`finally` pattern makes that impossible by construction.

> **Key takeaway:** the engine pools connections, `pool_pre_ping` keeps them
> healthy, a session is one request's conversation, and `get_db`'s
> `yield`/`finally` guarantees every session is closed — success or failure.

---

## 4. The Two-URL Pattern (pooler vs direct)

This is the single most confusing part of Supabase for newcomers, so we treat
it carefully. **XQuesty uses two different database URLs for two different
jobs.** They appear in `config.py` as `DATABASE_URL` and `DIRECT_URL`.

### Why two URLs at all?

There are two *kinds* of database work, with opposite needs:

1. **The running web app** makes **many short requests**. It wants to share a
   small number of database connections among thousands of brief queries. This
   is what a **connection pooler** is for.
2. **Migrations** (schema changes / DDL) are **rare, long, and stateful**. They
   need a plain, full-featured connection that supports every Postgres feature.

A pooler optimized for case 1 is actually *bad* at case 2, and vice versa. So
Supabase exposes both, and we use the right tool for each job.

### The comparison

| | `DATABASE_URL` (Transaction Pooler) | `DIRECT_URL` (Direct Connection) |
|---|---|---|
| **Purpose** | Fast multiplexing of many short web requests | Schema changes / DDL (migrations) |
| **Host** | `aws-0-<region>.pooler.supabase.com` | `db.<project-ref>.supabase.co` |
| **Port** | `6543` | `5432` |
| **Username** | `postgres.<project-ref>` | `postgres` |
| **Used by** | The **FastAPI app** (the engine in §3) | **Alembic** migrations (§5) |

### What "transaction pooler" means and its caveat

A **transaction pooler** (Supabase uses PgBouncer in *transaction mode*) assigns
a real backend connection to a client **only for the duration of a single
transaction**, then reclaims it. This lets a handful of real connections serve a
huge number of clients — perfect for a web API where each request is a quick
in-and-out.

**The caveat:** because a connection is borrowed only per-transaction and is
*not* a stable session, the transaction pooler does **not reliably support**:

- **Session-level features** (anything that expects state to persist across
  statements outside a transaction),
- **Prepared statements** in the usual server-side way,
- **DDL** (schema changes like `CREATE TABLE`, `ALTER TABLE`).

That is exactly why migrations must **not** go through the transaction pooler.
This is the whole reason `DIRECT_URL` exists.

### The IPv6 / Windows caveat (read this twice)

The **direct connection** (`db.<project-ref>.supabase.co:5432`) is, on many
Supabase projects, **IPv6-only** unless you purchase the **IPv4 add-on**. If
your machine or network has no working IPv6 route, Alembic will fail to connect
to the direct host — typically a "network is unreachable" or a hang.

This bites Windows users in particular, where IPv6 routing to Supabase is often
flaky. **The common, reliable fallback is the SESSION pooler.** The session
pooler runs on the **pooler host** but on **port `5432`** and, unlike the
transaction pooler, gives you a **persistent session** that *does* support DDL
and migrations. It is reachable over IPv4.

So in practice, on Windows, `DIRECT_URL` is often set to the **session pooler**:

```text
# DIRECT_URL using the SESSION pooler (IPv4-friendly fallback)
postgresql://postgres.<project-ref>:<password>@aws-0-<region>.pooler.supabase.com:5432/postgres
```

A handy mental model of the three Supabase access modes:

| Mode | Host | Port | Persistent session? | Good for |
|---|---|---|---|---|
| Transaction pooler | pooler host | 6543 | No | The web app (many short requests) |
| Session pooler | pooler host | 5432 | Yes | Migrations when direct is unreachable (IPv4) |
| Direct connection | `db.<ref>.supabase.co` | 5432 | Yes | Migrations (needs IPv6 or the IPv4 add-on) |

> **Key takeaway:** the **app** uses the **transaction pooler** (6543) for
> speed; **Alembic** needs a **session-capable** connection for DDL — ideally
> the **direct** connection, but on Windows/IPv4 you fall back to the **session
> pooler** (port 5432 on the pooler host).

---

## 5. Migrations with Alembic

### What is a migration?

A **migration** is a small, versioned script that changes the database
**schema** — the structure of tables, columns, indexes, and constraints. Think
of migrations as **version control for your database structure**, the way Git is
version control for your code.

Why do we need them? Because once real data exists, you cannot just delete and
recreate tables. You must **evolve** the schema in controlled, repeatable steps
that every developer and every environment (dev, staging, production) applies in
the same order. **Alembic** is the migration tool that pairs with SQLAlchemy.

### DDL vs DML

- **DDL** = *Data Definition Language*: statements that change **structure** —
  `CREATE TABLE`, `ALTER TABLE`, `DROP TABLE`, `CREATE INDEX`. Migrations are
  made of DDL.
- **DML** = *Data Manipulation Language*: statements that change **data** —
  `INSERT`, `UPDATE`, `DELETE`, `SELECT`. This is what the app does at runtime.

### Autogenerate vs manual migrations

| | Autogenerate | Manual |
|---|---|---|
| How | Alembic compares your **models** (everything under `Base`) to the **current DB** and writes the diff | You write the `upgrade()`/`downgrade()` body yourself |
| Best for | Routine changes: new table, new column | Tricky changes: data backfills, renames, custom SQL |
| Caveat | Always **review** the generated script — it can miss or misread things | More effort, but full control |

Autogenerate is why `Base` matters so much: Alembic can only "see" a table if
its model inherits from the same `Base` the migration environment imports.

### upgrade / downgrade

Every migration file defines two functions:

```python
def upgrade():
    # apply the change going FORWARD
    op.create_table(
        "users",
        sa.Column("id", sa.Integer, primary_key=True),
        sa.Column("email", sa.String, nullable=False, unique=True),
        # ...
    )

def downgrade():
    # undo the change, going BACKWARD
    op.drop_table("users")
```

- **`upgrade()`** moves the schema *forward* to the new version.
- **`downgrade()`** reverses it, so you can roll back a bad migration.

Illustrative commands (you do not need to memorize these now):

```text
alembic revision --autogenerate -m "create users table"   # generate
alembic upgrade head                                       # apply forward
alembic downgrade -1                                       # roll back one step
```

### Why Alembic uses `DIRECT_URL`, not `DATABASE_URL`

Migrations are **DDL**, and as we learned in §4, the **transaction pooler
(`DATABASE_URL`) cannot run DDL reliably**. Alembic therefore connects through
**`DIRECT_URL`** — the direct connection (or, on Windows, the session-pooler
fallback) — which provides a stable, session-capable connection that fully
supports `CREATE TABLE`, `ALTER TABLE`, and friends.

> **Key takeaway:** migrations are versioned, reversible schema changes (DDL).
> They run through `DIRECT_URL` precisely because the app's transaction pooler
> is not built to run DDL.

---

## 6. Planned Data Model

> Reminder: **none of these tables exist yet.** This is the target schema for
> upcoming sprints. Column lists are illustrative and will be refined when each
> table is actually implemented.

### ASCII entity-relationship overview

```text
                         +-----------------+
                         |      User       |
                         | id (PK)         |
                         | email (unique)  |
                         | password_hash   |
                         | role            |
                         +--------+--------+
                                  | 1
                 +----------------+----------------+
              1  |                                 |  1
        +--------v--------+               +--------v---------+
        | CandidateProfile|               | RecruiterProfile |
        | user_id (FK)    |               | user_id (FK)     |
        +--------+--------+               +--------+---------+
                 | 1                               | 1
                 | many                            | many
        +--------v--------+               +--------v---------+
        |       CV        |               |   (posts jobs)   |
        | candidate_id FK |               +--------+---------+
        +-----------------+                        |
                                                   |
   +--------------+        many        +-----------v------+   many   +-----------+
   |   Company    |--------------------|       Job        |----------| Recruiter |
   | id (PK)      | 1                  | id (PK)          |  1        | (via FK)  |
   | name         |                    | company_id (FK)  |          +-----------+
   +--------------+                    | recruiter_id(FK) |
                                       | title, status    |
                                       +---------+--------+
                                                 | 1
                                                 | many
                                       +---------v----------+
              CandidateProfile  1   M  |    Application     |  associative table:
              ------------------------>| job_id (FK)        |  links Candidate <-> Job
                                       | candidate_id (FK)  |  (many-to-many)
                                       | status             |
                                       +---------+----------+
                                                 | 1
                                                 | many
                                       +---------v----------+
                                       |     Interview      |
                                       | application_id (FK)|
                                       | scheduled_at, mode |
                                       +--------------------+

   +-----------------+      +---------------------------------+
   |  Notification   |      |           MatchScore            |
   | user_id (FK)    |      | job_id (FK), candidate_id (FK)  |
   | type, payload   |      | score                           |
   +-----------------+      +---------------------------------+
```

### 6.1 `User`

The central identity table. One row per person, regardless of whether they are a
candidate, recruiter, or admin. A `role` column distinguishes them.

| Column | Type | Notes |
|---|---|---|
| `id` | integer / uuid | **Primary key** |
| `email` | string | **Unique**, used to log in |
| `password_hash` | string | Hashed password — never store plaintext |
| `role` | enum(`candidate`,`recruiter`,`admin`) | Drives permissions |
| `created_at` | timestamp | When the account was created |

### 6.2 `CandidateProfile`  *(implemented in Sprint 3)*

Extra information that only makes sense for a candidate. Kept separate from
`User` so the identity table stays small and role-specific data is isolated.
Table name: `candidate_profiles`. Full design + rationale in
[`../sprints/sprint-03-candidate-module/SPRINT_ARCHITECTURE.md`](../sprints/sprint-03-candidate-module/SPRINT_ARCHITECTURE.md) §3.

| Column | Type | Notes |
|---|---|---|
| `id` | UUID | Primary key (non-sequential) |
| `user_id` | Integer FK → `users.id`, UNIQUE, `ON DELETE CASCADE` | **One-to-one** with a `User` of role `candidate` |
| `first_name` | String(100), NOT NULL | Required |
| `last_name` | String(100), NOT NULL | Required |
| `phone` | String(20), nullable | Format-validated when present |
| `country` | String(100), nullable | Location |
| `city` | String(100), nullable | Location |
| `headline` | String(200), nullable | One-line professional tagline |
| `bio` | Text, nullable (≤2000 app) | Free-text summary |
| `profile_picture_url` | String(500), nullable | Avatar: an uploaded file at `/files/avatars/…` (Sprint 12) or an external URL |
| `gender` | String(20), nullable | *(Sprint 12)* `male`/`female`/`other`; drives the fallback avatar. Migration `a1c2e3f4d5b6` |
| `created_at` | timestamp(tz), default now | Audit |
| `updated_at` | timestamp(tz), default now, onupdate now | Audit |

> Refines the earlier high-level sketch (which used `full_name`/`location`) into
> the granular fields actually built in Sprint 3. **Sprint 12** added the nullable
> `gender` column (fallback avatar) and real avatar **uploads** stored under
> `backend/uploads/avatars/` and served at `/files/avatars/<uuid>.<ext>`.

### 6.3 `RecruiterProfile`  *(implemented in Sprint 4)*

The recruiter-side counterpart to `CandidateProfile`. Table name:
`recruiter_profiles`. Full design + rationale in
[`../sprints/sprint-04-recruiter-module/SPRINT_ARCHITECTURE.md`](../sprints/sprint-04-recruiter-module/SPRINT_ARCHITECTURE.md) §3.

| Column | Type | Notes |
|---|---|---|
| `id` | UUID | Primary key (non-sequential) |
| `user_id` | Integer FK → `users.id`, UNIQUE, `ON DELETE CASCADE` | **One-to-one** with a `User` of role `recruiter` |
| `first_name` | String(100), NOT NULL | Required |
| `last_name` | String(100), NOT NULL | Required |
| `phone` | String(20), nullable | Format-validated when present |
| `position` | String(150), nullable | e.g. "Senior Technical Recruiter" |
| `department` | String(150), nullable | e.g. "Engineering" |
| `bio` | Text, nullable (≤2000 app) | Free-text summary |
| `created_at` | timestamp(tz), default now | Audit |
| `updated_at` | timestamp(tz), default now, onupdate now | Audit |

> `company_id` (linking a recruiter to a `Company`) is deferred to the Company
> sprint; Sprint 4 builds the standalone recruiter profile.

### 6.4 `Company`

An employer that posts jobs.

| Column | Type | Notes |
|---|---|---|
| `id` | integer / uuid | Primary key |
| `name` | string | Company name |
| `website` | string | Optional |
| `created_at` | timestamp | |

### 6.5 `Job`

A job posting. Belongs to a company and is owned by a recruiter.

| Column | Type | Notes |
|---|---|---|
| `id` | integer / uuid | Primary key |
| `company_id` | FK → `Company.id` | The hiring company |
| `recruiter_id` | FK → `User.id` / `RecruiterProfile.id` | Who posted it |
| `title` | string | Role title |
| `description` | text | Full job description |
| `location` | string | Where the role is based / remote |
| `status` | enum(`open`,`closed`,`draft`) | Lifecycle state |
| `created_at` | timestamp | |

### 6.6 `CV`

A candidate's uploaded résumé plus machine-extracted data.

| Column | Type | Notes |
|---|---|---|
| `id` | integer / uuid | Primary key |
| `candidate_id` | FK → `CandidateProfile.id` | Owner of the CV |
| `file_url` | string | Where the file is stored (e.g. Supabase Storage) |
| `parsed_data` | JSON | Structured data extracted from the CV |

### 6.7 `Application`

A candidate applying to a job. **This is the associative (join) table** that
models the many-to-many relationship between candidates and jobs (see §7).

| Column | Type | Notes |
|---|---|---|
| `id` | integer / uuid | Primary key |
| `job_id` | FK → `Job.id` | The job applied to |
| `candidate_id` | FK → `CandidateProfile.id` | The applicant |
| `status` | enum(`submitted`,`screening`,`interview`,`offer`,`rejected`) | Pipeline stage |
| `created_at` | timestamp | When they applied |

### 6.8 `Interview`

A scheduled interview attached to one application.

| Column | Type | Notes |
|---|---|---|
| `id` | integer / uuid | Primary key |
| `application_id` | FK → `Application.id` | The application being interviewed |
| `scheduled_at` | timestamp | When it happens |
| `mode` | enum(`onsite`,`video`,`phone`) | How it happens |
| `notes` | text | Optional feedback |

### 6.9 `Notification`

An in-app message for a user.

| Column | Type | Notes |
|---|---|---|
| `id` | integer / uuid | Primary key |
| `user_id` | FK → `User.id` | Recipient |
| `type` | string / enum | e.g. `application_status_changed` |
| `payload` | JSON | Structured details for rendering |
| `read_at` | timestamp (nullable) | `NULL` = unread |

### 6.10 `MatchScore`

An AI-computed compatibility score between a candidate and a job — the
"intelligent" part of the platform.

| Column | Type | Notes |
|---|---|---|
| `id` | integer / uuid | Primary key |
| `job_id` | FK → `Job.id` | The job |
| `candidate_id` | FK → `CandidateProfile.id` | The candidate |
| `score` | numeric / float | Higher = better fit |

---

## 7. Relationships and Cardinality

**Cardinality** describes *how many* rows on one side relate to *how many* rows
on the other. There are three classic shapes. Below, each is illustrated with
XQuesty's own domain.

### One-to-one (1:1)

One row here matches exactly one row there.

- **`User` ⟷ `CandidateProfile`**, and **`User` ⟷ `RecruiterProfile`.**
  Each user has *at most one* profile of the appropriate type, and each profile
  belongs to exactly one user. We model this by putting a **unique** `user_id`
  foreign key on the profile table.

```text
User (1) ───────── (1) CandidateProfile      via unique user_id FK
```

### One-to-many (1:N)

One row here matches many rows there; each of those points back to exactly one
here.

- **`Company` (1) → `Job` (N).** A company has many jobs; each job belongs to
  one company. The "many" side (`Job`) carries the foreign key `company_id`.
- **`Job` (1) → `Application` (N).** A job receives many applications.
- **`Application` (1) → `Interview` (N).** An application can have several
  interview rounds.
- **`User` (1) → `Notification` (N).** A user has many notifications.

```text
Company (1) ───< Job (N)        Job (1) ───< Application (N)
```

The rule of thumb: **the foreign key always lives on the "many" side.**

### Many-to-many (M:N), modeled via `Application`

A candidate can apply to many jobs, and a job can receive applications from many
candidates. That is a **many-to-many** relationship. Relational databases cannot
store M:N directly; you model it with an **associative table** (also called a
**join** or **junction** table) that holds a foreign key to each side.

In XQuesty, **`Application` *is* that associative table** between
`CandidateProfile` and `Job`:

```text
CandidateProfile (N) ───< Application >─── (M) Job
                          (job_id FK,
                           candidate_id FK)
```

Crucially, `Application` is more than a bare link — it carries its **own
attributes** (`status`, `created_at`) and even has its own children
(`Interview`). That is the typical reason a join table becomes a first-class
entity rather than an invisible bridge: the *relationship itself* has data.

> **Key takeaway:** put foreign keys on the "many" side for 1:N; for M:N,
> introduce a join table — and when that relationship needs its own data
> (like an application's status), the join table becomes a full entity.

---

## 8. Indexing and Constraints

**Constraints** are rules the database *enforces* about valid data.
**Indexes** are data structures that make lookups *fast*. They are related but
distinct, and good schema design uses both deliberately.

### Primary keys (PK)

Every table gets a **primary key**: a column (usually `id`) whose value is
**unique** and **not null**, identifying each row. Postgres automatically
creates a unique index on the primary key, so lookups by `id` are fast. The PK
is the anchor that foreign keys point at.

### Unique constraints

A **unique constraint** forbids duplicate values in a column. The clearest
example is `User.email`: two accounts must never share an email, both for login
correctness and data integrity. A unique constraint also creates an index, so
looking a user up by email is fast — which is convenient, because login does
exactly that on every sign-in.

### Foreign keys (FK)

A **foreign key** is a column whose value must match a primary key in another
table (or be null). For example, `Job.company_id` must reference an existing
`Company.id`. Foreign keys enforce **referential integrity**: you cannot create
a job for a company that does not exist, and (depending on the delete rule) you
cannot orphan rows.

> **Important:** Postgres does **not** automatically index foreign-key columns.
> You usually want to **add an index on FK columns yourself**, because you query
> across them constantly (e.g. "all applications for this job").

### What to index, and why

An index is like a book's index: instead of scanning every row (a "full table
scan"), the database jumps straight to the matching rows. Indexes make **reads**
faster but make **writes** slightly slower (the index must be updated too) and
use disk space — so you index *intentionally*, not everywhere.

| Index this | Because |
|---|---|
| Primary keys | Automatic; every row lookup by id |
| `User.email` (unique) | Every login looks up by email |
| Foreign keys (`company_id`, `job_id`, `candidate_id`, …) | You filter/join on them constantly |
| Columns used in `WHERE`/`ORDER BY` (e.g. `Job.status`, `created_at`) | Speed up filtering and sorting |
| `(job_id, candidate_id)` on `Application` (composite unique) | Prevent a candidate applying to the same job twice |

### Other useful constraints

- **`NOT NULL`** — the column must always have a value (e.g. `email`).
- **`CHECK`** — a custom rule (e.g. `score >= 0`).
- **`DEFAULT`** — a value used when none is given (e.g. `created_at = now()`).

> **Key takeaway:** constraints protect *correctness* (PK, unique, FK,
> NOT NULL, CHECK); indexes protect *speed*. Always index foreign keys and the
> columns you filter on — Postgres won't do the FK ones for you.

---

## 9. Naming Conventions

Consistency in naming makes a schema readable and predictable. XQuesty follows
these rules:

| Rule | Choice | Example |
|---|---|---|
| **Case** | `snake_case` for all tables and columns | `password_hash`, `created_at` |
| **Table names** | **plural** nouns | `users`, `jobs`, `applications` |
| **Model classes** | **singular**, `PascalCase` | `class User`, `class Job` |
| **Primary key** | `id` | `users.id` |
| **Foreign keys** | `<referenced_singular>_id` | `company_id`, `candidate_id` |
| **Booleans** | `is_` / `has_` prefix | `is_active`, `has_cv` |
| **Timestamps** | `_at` suffix | `created_at`, `updated_at`, `read_at` |

### Plural tables vs singular models — the decision

We chose **plural table names** (`users`) but **singular model classes**
(`User`). The reasoning:

- A **table holds a collection** of rows, so a plural name reads naturally:
  `SELECT * FROM users`.
- A **model instance is one thing**, so `User()` reads as "a single user".

SQLAlchemy lets us map them explicitly with `__tablename__ = "users"`, so both
conventions coexist cleanly. (The alternative — singular everywhere — is also
valid; the rule that matters most is *pick one and never deviate*.)

### Timestamps

Most tables carry a `created_at` (and often `updated_at`) of type
`timestamptz` (timestamp **with time zone**). Always storing timezone-aware
timestamps avoids painful ambiguity when users span multiple regions.

> **Key takeaway:** `snake_case` columns, **plural** tables, **singular** model
> classes, `id` PKs, `<thing>_id` FKs, `_at` timestamps — applied uniformly so
> the schema is self-explanatory.

---

## 10. Glossary

| Term | Definition |
|---|---|
| **ORM** (Object-Relational Mapper) | A library that maps database rows to programming-language objects and back, so you work with classes/attributes instead of writing SQL by hand. XQuesty uses SQLAlchemy 2.0. |
| **Migration** | A versioned, reversible script that changes the database **schema** (structure). Version control for your database. Managed by Alembic. |
| **DDL** (Data Definition Language) | SQL that changes **structure**: `CREATE TABLE`, `ALTER TABLE`, `DROP TABLE`, `CREATE INDEX`. Migrations are made of DDL. (Contrast: **DML** changes data — `INSERT`/`UPDATE`/`DELETE`/`SELECT`.) |
| **Connection pooler** | A middleware (e.g. PgBouncer, which Supabase uses) that keeps a small set of real database connections and shares them among many clients, so short web requests don't each pay the cost of opening a new connection. |
| **Foreign key (FK)** | A column whose value must match a primary key in another table (or be null). Enforces **referential integrity** — you can't reference a row that doesn't exist. |
| **Index** | A data structure that lets the database find rows quickly without scanning the whole table. Speeds up reads; slightly slows writes. |
| **Session** | In SQLAlchemy, your "conversation" with the database for one unit of work (often one HTTP request). It tracks loaded/changed objects and turns them into SQL at commit time. Created by `SessionLocal()` and closed by `get_db`. |
| **Transaction** | A group of database operations that succeed or fail **as a unit** (all-or-nothing). If anything fails, the whole group is rolled back, keeping data consistent. We control this explicitly with `commit()` / `rollback()`. |
| **Primary key (PK)** | A column (usually `id`) that uniquely identifies each row; never null, never duplicated. |
| **Engine** (SQLAlchemy) | The object that owns the connection pool and knows how to talk to a specific database, created with `create_engine(...)`. |
| **`Base`** | The declarative parent class all ORM models inherit from; its registry lets SQLAlchemy/Alembic know about every table. |

---

### Final reminder

This document describes the **intended** database architecture. As of Sprint 0
the connection layer (`engine`, `SessionLocal`, `Base`, `get_db`) exists and is
configured for the two-URL Supabase pattern, but **no application tables have
been created**. Each entity in §6 will be implemented — model first, then an
Alembic migration through `DIRECT_URL` — in the sprints to come.

---

## MVC Architecture (the database's place in MVC)

Everything in this document is the **Model** layer of XQuesty's
Model–View–Controller design — the *data*: what it is, how it is shaped, and how
it is stored. See the full picture in
[`PROJECT_ARCHITECTURE.md` → MVC Architecture](PROJECT_ARCHITECTURE.md#mvc-architecture).

| Model building block | What it is | Files |
|----------------------|------------|-------|
| **ORM models** | Python classes mapped to tables (the canonical data shape) | `app/models/user.py` (and future entities from §6) |
| **DB session / config** | Engine, `SessionLocal`, `Base`, `get_db`, settings | `app/core/database.py`, `app/core/config.py` |
| **Migrations** | Versioned scripts that build the schema in Postgres | `alembic/versions/*.py` |
| **(API-boundary data shapes)** | Pydantic schemas — also Model, but documented in `API_ARCHITECTURE.md` | `app/schemas/*.py` |

**Why the database layer is Model, not Controller.** It *stores and describes
data* — it contains no HTTP routing (Controller) and no UI (View). Controllers
(routers/services) reach the Model only through `get_db()`; they never open their
own connections. This boundary is what keeps data access in one place.

**Model first, then migration.** The ORM model (e.g. `User`) is the source of
truth for the data shape; the Alembic migration is how that shape becomes a real
table via `DIRECT_URL`. Both are Model artifacts — one is the Python view of the
data, the other is the physical schema change.

## Recruiter Dashboard / Job Sharing / Applicants upgrade

Schema changes (migration `b2d4f6a8c1e3`):

- `recruiter_profiles`: `profile_picture_url` (nullable), `gender` (nullable).
- `job_offers`: `is_active` (NOT NULL, server_default true), `archived_at`
  (nullable); job status set now includes `archived`.
- `job_offer_links`: `regenerated_at` (nullable).

Migration chain is linear and single-head:
`a1c2e3f4d5b6 -> b2d4f6a8c1e3 (this upgrade) -> 57d9ab212763 (concurrent Sprint 17
admin control center)`.

## Sprint 17 — Advanced Admin Control Center (migration `57d9ab212763`)
New tables (additive, safe on populated DB):
- **`admin_profiles`** — `id` (UUID PK), `user_id` (FK→users, UNIQUE, CASCADE,
  indexed), `full_name`, `avatar_path`, `gender`, `phone`, timestamps. One-to-one
  with an admin account (admins have no candidate/recruiter profile).
- **`api_keys`** — `id` (UUID PK), `provider` (unique, indexed, e.g. `openai`),
  `encrypted_key` (Fernet ciphertext — never returned), `masked_key`
  (`sk-****abcd`), `is_active`, timestamps.
- **`users`** += `disabled_at`, `disabled_reason` (nullable; set when an admin
  disables an account). `candidate_profiles.gender` already existed (Sprint 12).
Avatars are stored on disk under `backend/uploads/avatars/<uuid>.<ext>` and served
at `/files/avatars/…`; the DB only stores the filename in `admin_profiles.avatar_path`.
