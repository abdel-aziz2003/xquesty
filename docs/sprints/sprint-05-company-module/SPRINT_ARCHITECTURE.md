# Sprint 5 — Architecture (Company Module)

> **Sprint goal:** Let a recruiter **create and manage a company profile**. This
> adds a new table (`company_profiles`, one-to-one with the recruiter's `users`
> row), a CRUD API under `/company/profile`, and a React Company Profile page
> wired into the recruiter dashboard.

**Builds on Sprint 4:** the recruiter role and recruiter profile already exist
(JWT auth, `users` table, `require_role("recruiter")`, the recruiter dashboard).
Sprint 5 introduces the **organisation** a recruiter hires for.

**Why this matters for later sprints:** a job offer belongs to a **company**, not
to a person. Sprint 5 creates that company entity and links it to its owning
recruiter, so Sprint 6 (Jobs) can attach `company_id` to every job.

**Out of scope (do NOT build yet):** jobs/offers, multiple recruiters per company
(teams), company logo file upload (we store a `logo_url` **string**; real upload
is a later sprint), a public company directory, candidate-facing company pages.

---

## 1. What we are building

**Backend**
- New `CompanyProfile` SQLAlchemy model + Alembic migration → `company_profiles` table.
- Pydantic schemas: `CompanyProfileCreate`, `CompanyProfileUpdate`, `CompanyProfileOut`.
- `company_service.py` (business logic) + `routers/company.py` (HTTP).
- Endpoints: **GET / POST / PUT** `/company/profile` (the current recruiter's own
  company) and **GET** `/company/profile/{id}` (fetch a specific company).
- Authorization: own-company endpoints require the **recruiter** role; fetch-by-id
  is available to any authenticated user (candidates will view companies later).

**Frontend**
- `CompanyProfilePage` (the screen) + `CompanyProfileForm` (the form component).
- `companyApi.js` (the API client) reusing the Sprint 2 axios instance (Bearer +
  refresh inherited).
- A new protected route `/company/profile`.
- Recruiter dashboard integration: the **"Company"** sidebar nav item and the
  **"Manage Company"** quick action point at `/company/profile`; a **"My Company"**
  entry is the recruiter's way in.
- One page, two modes: **create** (no company yet) and **edit** (company exists).

---

## 2. Decisions (recommended defaults — confirm before coding)

| Decision | Recommended | Why / alternative |
|----------|-------------|-------------------|
| **Company primary key** | `UUID` (`id`) | Non-sequential → a company id can be shared/linked (jobs will reference it) without leaking how many companies exist. |
| **`recruiter_id` key type** | **Integer** FK → `users.id` | The owning recruiter is a `users` row (integer id, Sprint 2). The company's *own* id is a UUID; the owner FK is an integer. |
| **Owner column name** | `recruiter_id` | Per the sprint spec. It references the recruiter **user**; the recruiter role is enforced at the API. (Alt: FK to `recruiter_profiles.id` — rejected to keep one consistent "owned-by-user" pattern with candidate/recruiter profiles.) |
| **Recruiter ↔ Company cardinality** | **One-to-one** (unique `recruiter_id`) | "One recruiter → one company profile" (sprint rule). Enforced by a UNIQUE constraint. Teams (many recruiters per company) are a future sprint. |
| **Delete behavior** | FK `ON DELETE CASCADE` | Deleting the recruiter user removes their company profile (no orphan rows). |
| **PUT semantics** | Partial update (apply only provided fields) | Same UX as Sprint 3/4. Missing company → 404 (create first via POST). |
| **`description` storage** | `Text` (unbounded in DB) + 5000-char app limit | Company descriptions can be long; the DB type is `Text`, validation caps length. |
| **`company_size`** | constrained **string** from a fixed set | Stored as a label (e.g. `"201-500"`); validated against an allow-list (see §7). (Alt: integer range columns — overkill now.) |
| **Logo / links** | store **URL strings** now | Real file upload to object storage is a later sprint; today `logo_url` holds a link. |
| **Who can create a company** | role == `recruiter` only | Enforced with `require_role("recruiter")`. |
| **Who can read a company by id** | any authenticated user | So candidates can view a company on a job later. Own GET/POST/PUT stay recruiter-only. |

These shape the code; the rest of this document assumes the **recommended**
column. Tell me to change any and I'll update the plan before writing code.

---

## 3. Database: the `company_profiles` table

A company is **separate** from the recruiter's identity and profile on purpose:
`users` stays authentication-focused, `recruiter_profiles` is the *person*, and
`company_profiles` is the *organisation*. Jobs (Sprint 6) will reference the
company by its UUID.

| Column | Type | Constraints | Why it exists |
|--------|------|-------------|---------------|
| `id` | `UUID` | PK, default `uuid4` | The company's stable identifier; jobs will FK to this. UUID so it can be referenced/shared without revealing record counts. |
| `recruiter_id` | `Integer` | FK → `users.id`, **UNIQUE**, NOT NULL, `ON DELETE CASCADE`, indexed | Links the company to exactly one owning recruiter (one-to-one). UNIQUE = at most one company per recruiter. |
| `company_name` | `String(200)` | NOT NULL | Required identity field; shown in the header and on future job posts. |
| `industry` | `String(100)` | nullable | E.g. "Technology · Software"; used for filtering/matching later. |
| `website` | `String(500)` | nullable, http(s) URL | The company's site. |
| `location` | `String(200)` | nullable | HQ / primary location (e.g. "San Francisco, CA"). |
| `company_size` | `String(50)` | nullable, allow-list | Headcount band (e.g. "201-500"). |
| `description` | `Text` | nullable, ≤5000 chars (app) | "About the company" free text. |
| `logo_url` | `String(500)` | nullable | Link to the company logo (real upload comes later). |
| `linkedin_url` | `String(500)` | nullable, http(s) URL | The company's LinkedIn page. |
| `created_at` | `DateTime(tz)` | server default `now()` | Audit: when created. |
| `updated_at` | `DateTime(tz)` | server default `now()`, `onupdate now()` | Audit: when last changed. |

### Why each field (taught)
- **`id` (UUID)** — a stable, non-guessable key that **jobs will reference** in
  Sprint 6 (`jobs.company_id → company_profiles.id`).
- **`recruiter_id` (FK, unique)** — makes the company *belong to* a recruiter, and
  UNIQUE makes it *one-to-one* (one recruiter cannot own two companies; a company
  is owned by exactly one recruiter for now).
- **`company_name` (NOT NULL)** — the minimum a company needs to be meaningful.
- **`industry` / `location` / `company_size`** — the structured facts shown as
  header chips and used for future search/matching.
- **`website` / `linkedin_url`** — the company's online presence (validated URLs).
- **`description`** — the "About Company" story.
- **`logo_url`** — visual identity; stored as a URL for now.
- **`created_at` / `updated_at`** — the audit columns every XQuesty table carries.

### Relationships
```
users (1) ───────── (1) company_profiles            (future) company_profiles (1) ── (N) jobs
   id  ◄──── recruiter_id (UNIQUE FK, ON DELETE CASCADE)         id ◄──── company_id
```
- **One-to-one** today: one recruiter `users` row owns at most one company.
- SQLAlchemy: `CompanyProfile.recruiter` ↔ `User.company_profile`
  (`relationship(..., uselist=False)` on the User side; a small documented edit to
  `models/user.py`, exactly like the candidate/recruiter back-references).
- **Forward-looking:** Sprint 6 adds `jobs.company_id → company_profiles.id`
  (one company → many jobs). Nothing about that is built now, but the UUID PK is
  chosen with it in mind.

### Indexes & constraints
- **Primary key** on `id` (UUID).
- **Unique index** on `recruiter_id` (enforces one-to-one **and** makes
  "find my company by recruiter_id" fast — the most common query).
- **Foreign key** `recruiter_id → users.id` with `ON DELETE CASCADE`.
- **NOT NULL** on `company_name`.
- Length limits (`String(n)`) are DB-level guards; Pydantic adds friendlier
  app-level validation (see §7).

### Migration
- Generated with Alembic autogenerate against **`DIRECT_URL`** (port 5432), same
  as Sprints 2–4: `alembic revision --autogenerate -m "create company_profiles table"`
  then `alembic upgrade head`.
- `models/__init__.py` must import `CompanyProfile` so autogenerate sees it.
- The migration `op.create_table("company_profiles", ...)` adds the unique
  constraint + index on `recruiter_id`, the FK, and NOT NULL on `company_name`.
  It is reviewed before `upgrade head`.

---

## 4. Backend layered design

```
routers/company.py          HTTP endpoints (GET/POST/PUT /company/profile, GET /{id})
      │ calls
services/company_service.py  business logic (get/create/update, ownership, 404/409)
      │ reads/writes
models/company.py            SQLAlchemy CompanyProfile table (Base)
      │ shaped by
schemas/company.py           Pydantic CompanyProfileCreate/Update/Out
      │ guarded by
core/deps.py                 get_current_user, require_role("recruiter")   (reused)
```

Same discipline as Sprints 3–4: the **router** only handles HTTP and delegates;
the **service** holds the rules (does a company already exist for this recruiter?
is the caller the owner?); the **model** is the table; the **schemas** validate
input/output. A router never queries the DB for business decisions — it asks the
service.

---

## 5. API endpoints (Sprint 5)

| Method | Path | Auth | Body / params | Returns |
|--------|------|------|---------------|---------|
| GET  | `/company/profile` | bearer, **recruiter** | — | `200 CompanyProfileOut` · `404` if none yet |
| POST | `/company/profile` | bearer, **recruiter** | `CompanyProfileCreate` | `201 CompanyProfileOut` · `409` if one exists |
| PUT  | `/company/profile` | bearer, **recruiter** | `CompanyProfileUpdate` | `200 CompanyProfileOut` · `404` if none yet |
| GET  | `/company/profile/{id}` | bearer (any role) | path `id` (UUID) | `200 CompanyProfileOut` · `404` |

Rules:
- The own-company routes resolve the company **from the access token** (the
  service looks up `recruiter_id = current_user.id`) — a recruiter can never act
  on another recruiter's company through these routes.
- `404` on GET/PUT means "no company yet" → the frontend shows the empty create
  form. `409` on POST means "already created" → the frontend switches to edit.
- `CompanyProfileOut` is the only shape returned; it never exposes anything beyond
  the table's public columns.

### Request → response flow (create)
```
Browser ──POST /company/profile {company_name,...}  Authorization: Bearer──► FastAPI
   deps: get_current_user + require_role("recruiter")
   router → service.create_company(db, recruiter_id, data)
        exists? → 409 ; else INSERT company_profiles → 201 CompanyProfileOut
◄── 201 {id, recruiter_id, company_name, ..., created_at, updated_at}
```

---

## 6. Frontend architecture & dashboard integration

```
App.jsx (Routes)
  ├─ "/dashboard"          <RequireAuth><Dashboard/></RequireAuth>  (role dispatcher)
  ├─ "/recruiter/profile"  <RequireAuth><RecruiterProfile/></RequireAuth>
  └─ "/company/profile"    <RequireAuth><CompanyProfilePage/></RequireAuth>  (protected, NEW)

pages/CompanyProfile.jsx   loads the company, picks create/edit mode, renders header + form
components/company/CompanyProfileForm.jsx  controlled form (fields + validation + submit)
services/companyApi.js     getMyCompany(), createCompany(), updateCompany(), getCompanyById()
```

### Navigation (STEP 5)
```
Login ──► Recruiter Dashboard ──"Company" / "Manage Company"──► /company/profile
                                                                    │
                                              company exists? ── yes ─► EDIT (header + form pre-filled)
                                                          └──────────── no  ─► CREATE (empty form)
```
- The recruiter dashboard's **"Company"** sidebar item and **"Manage Company"**
  quick action are repointed from `/recruiter/profile` to `/company/profile`.
  The recruiter's personal profile stays reachable (via Settings / a secondary
  link). A **"My Company"** label is the recruiter's clear entry point.
- `/company/profile` is wrapped in `RequireAuth`; guests are bounced to `/login`
  and returned after login (Sprint 2 logic).
- On mount the page calls `getMyCompany()`:
  - **200** → show the company header + edit form (prefilled).
  - **404** → show the empty create form.
  - **403** → "Only recruiter accounts can manage a company profile."

### Page composition (matches the approved Stitch design)
The page renders inside the shared recruiter `DashboardLayout` shell (sidebar +
top bar) so it is consistent with the dashboards:
- **Company header** card — logo, company name, industry, meta chips
  (website / location / size), and an "Edit company" button.
- **About Company** card + **Social Links** card (LinkedIn / Website).
- **Profile completion** card (circular ring + checklist) + **Quick actions**.
- In **create/edit** mode the same fields are presented as the
  `CompanyProfileForm`.

### One page, two modes (why)
Create and edit share the same fields and form. One page avoids duplicating the
UI: the only difference is whether submit calls `createCompany` (POST) or
`updateCompany` (PUT), decided by whether a company already loaded — identical to
the candidate/recruiter profile pages.

---

## 7. Validation (STEP 6) — taught, two layers

Validation happens **twice**, on purpose:

1. **Client-side (View/Controller, fast feedback)** — the form checks before it
   ever calls the API.
2. **Server-side (Model/Pydantic, source of truth)** — the backend re-validates,
   because a client can be bypassed. The server is the real gatekeeper.

| Field | Rule | Where enforced |
|-------|------|----------------|
| `company_name` | **required**, 1–200 chars | client + Pydantic `min_length=1, max_length=200` |
| `industry` | optional, ≤100 chars | client + Pydantic `max_length=100` |
| `website` | optional; if present, http(s) URL, ≤500 | client regex + Pydantic `field_validator` |
| `location` | optional, ≤200 chars | client + Pydantic `max_length=200` |
| `company_size` | optional; one of `1-10`, `11-50`, `51-200`, `201-500`, `501-1000`, `1000+` | client `<select>` + Pydantic allow-list validator |
| `description` | optional, ≤5000 chars | client + Pydantic `max_length=5000` |
| `logo_url` | optional, http(s) URL, ≤500 | client + Pydantic |
| `linkedin_url` | optional, http(s) URL, ≤500 | client + Pydantic |

A failed server-side validation returns **`422 Unprocessable Entity`** with a
detail list (FastAPI default), surfaced above the form fields.

---

## 8. Security & authorization notes
- Every `/company/*` route requires a valid **access token** (`get_current_user`).
  No token → `401`.
- Own-company routes also require the **recruiter** role
  (`require_role("recruiter")`). A candidate calling them → `403`.
- Ownership is derived from the **token**, never from a client-supplied id — a
  recruiter cannot edit another recruiter's company via the own-company routes.
- `GET /company/profile/{id}` is intentionally readable by any authenticated user
  (future candidate-facing company view); it still returns only public columns.
- Input is validated server-side regardless of client checks (§7).

---

## 9. Prerequisites
- Sprints 2–4 complete and working: `users` table, JWT auth, a logged-in
  **recruiter** account to test with.
- `backend/.env` already has `DATABASE_URL`, `DIRECT_URL`, `SECRET_KEY`.
- No new third-party packages — UUID is built into SQLAlchemy 2.0 + Postgres.

---

## 10. Exit criteria
- [ ] `company_profiles` table created via Alembic (one-to-one with `users`, unique `recruiter_id`, CASCADE)
- [ ] `GET/POST/PUT /company/profile` and `GET /company/profile/{id}` work
- [ ] Own-company routes are recruiter-only; ownership comes from the token (401/403)
- [ ] Validation enforced server-side (422) and mirrored client-side
- [ ] Recruiter dashboard "Company"/"Manage Company" → protected Company Profile page
- [ ] Company page supports **create** (empty) and **edit** (pre-filled) modes; persists on reload
- [ ] Tests pass: create, update, retrieve (own + by id), validation failures, unauthorized
- [ ] Sprint 5 docs + Stitch chapter + MVC_MAPPING + screenshots + PDF
