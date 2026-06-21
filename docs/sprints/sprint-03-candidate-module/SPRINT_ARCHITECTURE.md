# Sprint 3 — Architecture (Candidate Module)

> **Sprint goal:** Let a candidate **create and manage a professional profile**.
> This adds a new table (`candidate_profiles`, one-to-one with `users`), a CRUD
> API under `/candidate/profile`, and a React profile page wired into the
> dashboard.

**Builds on Sprint 2:** authentication already exists (JWT, `users` table,
roles, `get_current_user`, `RequireAuth`). Sprint 3 is the first feature that
*belongs to a role* — only a **candidate** owns a candidate profile.

**Out of scope (do NOT build yet):** CV upload/parsing, recruiter profiles,
companies, jobs, applications, real image hosting. We store a
`profile_picture_url` **string** now; actual file upload to storage is a later
sprint. "Upload profile information" in this sprint means *filling in and saving
the structured profile fields*.

---

## 1. What we are building

**Backend**
- New `CandidateProfile` SQLAlchemy model + Alembic migration → `candidate_profiles` table.
- Pydantic schemas: `CandidateProfileCreate`, `CandidateProfileUpdate`, `CandidateProfileOut`.
- `candidate_service.py` (business logic) + `routers/candidate.py` (HTTP).
- Endpoints: **GET / POST / PUT** `/candidate/profile` (the current user's own
  profile) and **GET** `/candidate/profile/{id}` (fetch a specific profile).
- Authorization: own-profile endpoints require the **candidate** role; fetch-by-id
  is available to any authenticated user (recruiters will use it in a later sprint).

**Frontend**
- `CandidateProfilePage` (the screen) + `CandidateProfileForm` (the form component).
- `candidateApi.js` (the API client) reusing the Sprint 2 axios instance (so the
  Bearer token + refresh-on-401 interceptor are inherited automatically).
- A new protected route `/candidate/profile`.
- A **"My Profile"** link on the dashboard so a logged-in candidate can reach it.
- One page, two modes: **create** (no profile yet) and **edit** (profile exists).

---

## 2. Decisions (recommended defaults — confirm before coding)

| Decision | Recommended | Why / alternative |
|----------|-------------|-------------------|
| **Profile primary key** | `UUID` (`id`) | Non-sequential → a profile id can be shared/linked without leaking how many candidates exist. (Alt: integer, like `users`.) |
| **`user_id` key type** | **Integer** FK → `users.id` | Must match the existing `users.id`, which is an **integer** (Sprint 2). The *profile's own* id is a UUID; the FK is an integer. |
| **User ↔ Profile cardinality** | **One-to-one** (unique `user_id`) | A candidate has exactly one profile. Enforced by a UNIQUE constraint on `user_id`. |
| **Delete behavior** | FK `ON DELETE CASCADE` | Deleting a user removes their profile (no orphan rows). |
| **PUT semantics** | Partial update (apply only provided fields) | Simpler UX: the form can send changed fields. (Alt: strict replace.) A missing profile → 404 (create first via POST). |
| **`bio` storage** | `Text` (unbounded in DB) + 2000-char app limit | Bios can be long; the DB type is `Text`, the *validation* caps length. |
| **Profile picture** | store a **URL string** now | Real upload to object storage is a later sprint; today the field holds a link. |
| **Who can create a profile** | role == `candidate` only | A recruiter gets a recruiter profile in a later sprint. Enforced with a role guard. |
| **Who can read a profile by id** | any authenticated user | So recruiters can view candidates later. Own GET/POST/PUT stay candidate-only. |

These shape the code; the rest of this document assumes the **recommended**
column. Tell me to change any and I'll update the plan before writing code.

---

## 3. Database: the `candidate_profiles` table

A profile is **separate** from the `users` row on purpose: the identity table
(`users`) stays small and authentication-focused, while role-specific data lives
in its own table. This is the same "thin identity + per-role profile" pattern
described in `docs/architecture/DATABASE_ARCHITECTURE.md` §6.

| Column | Type | Constraints | Why it exists |
|--------|------|-------------|---------------|
| `id` | `UUID` | PK, default `uuid4` | The profile's stable identifier. UUID so it can be referenced/shared without revealing record counts. |
| `user_id` | `Integer` | FK → `users.id`, **UNIQUE**, NOT NULL, `ON DELETE CASCADE`, indexed | Links the profile to exactly one account (one-to-one). UNIQUE = at most one profile per user. |
| `first_name` | `String(100)` | NOT NULL | Required identity field; shown on the profile and in future search results. |
| `last_name` | `String(100)` | NOT NULL | Required identity field. |
| `phone` | `String(20)` | nullable, format-validated | Contact number; optional but format-checked when present. |
| `country` | `String(100)` | nullable | Location (country) for matching/filtering later. |
| `city` | `String(100)` | nullable | Location (city). |
| `headline` | `String(200)` | nullable | One-line professional tagline, e.g. "Junior Backend Developer". |
| `bio` | `Text` | nullable, ≤2000 chars (app) | Free-text summary / about-me. |
| `profile_picture_url` | `String(500)` | nullable | Link to an avatar image (real upload comes later). |
| `created_at` | `DateTime(tz)` | server default `now()` | Audit: when the profile was created. |
| `updated_at` | `DateTime(tz)` | server default `now()`, `onupdate now()` | Audit: when it last changed (drives "last saved"). |

### Why each field (taught)
- **`id` (UUID)** — primary keys must be stable and unique. A UUID is globally
  unique and non-guessable, which is friendlier for public profile links than a
  sequential integer.
- **`user_id` (FK, unique)** — this is what makes the profile *belong to* an
  account, and the UNIQUE constraint is what makes it *one-to-one*. Without
  UNIQUE you would silently allow two profiles per user.
- **`first_name` / `last_name` (NOT NULL)** — the minimum a profile needs to be
  meaningful; everything else can be filled in over time ("complete your profile").
- **`phone` / `country` / `city`** — contact + location; optional so a candidate
  can save early and complete later. Location feeds future job matching.
- **`headline` / `bio`** — the human story: a short hook and a longer summary.
- **`profile_picture_url`** — a visual identity; stored as a URL for now.
- **`created_at` / `updated_at`** — audit columns every table in XQuesty carries.

### Relationships
```
users (1) ───────── (1) candidate_profiles
   id  ◄──── user_id (UNIQUE FK, ON DELETE CASCADE)
```
- **One-to-one**: one `users` row has at most one `candidate_profiles` row.
- SQLAlchemy: `CandidateProfile.user` ↔ `User.candidate_profile`
  (`relationship(..., uselist=False)` on the User side; adding the back-reference
  is a small, documented edit to `models/user.py`).

### Indexes & constraints
- **Primary key** on `id` (UUID).
- **Unique index** on `user_id` (enforces one-to-one **and** makes
  "find my profile by user_id" fast — the most common query).
- **Foreign key** `user_id → users.id` with `ON DELETE CASCADE`.
- **NOT NULL** on `first_name`, `last_name` (DB-level guarantee of required data).
- Length limits (`String(n)`) are DB-level guards; Pydantic adds friendlier
  app-level validation (see §7).

### Migration
- Generated with Alembic autogenerate against **`DIRECT_URL`** (port 5432), same
  as Sprint 2: `alembic revision --autogenerate -m "create candidate_profiles table"`
  then `alembic upgrade head`.
- `models/__init__.py` must import `CandidateProfile` so autogenerate sees it.
- The migration will `op.create_table("candidate_profiles", ...)`, add the unique
  constraint on `user_id`, and the FK. It is reviewed before `upgrade head`.

---

## 4. Backend layered design

```
routers/candidate.py         HTTP endpoints (GET/POST/PUT /candidate/profile, GET /{id})
      │ calls
services/candidate_service.py business logic (get/create/update, ownership, 404/409)
      │ reads/writes
models/candidate.py           SQLAlchemy CandidateProfile table (Base)
      │ shaped by
schemas/candidate.py          Pydantic CandidateProfileCreate/Update/Out
      │ guarded by
core/deps.py                  get_current_user, require_role("candidate")   (reused)
```

Same discipline as Sprint 2: the **router** only handles HTTP and delegates; the
**service** holds the rules (does a profile already exist? is the caller the
owner?); the **model** is the table; the **schemas** validate input/output. A
router never queries the DB directly for business decisions — it asks the service.

---

## 5. API endpoints (Sprint 3)

| Method | Path | Auth | Body / params | Returns |
|--------|------|------|---------------|---------|
| GET  | `/candidate/profile` | bearer, **candidate** | — | `200 CandidateProfileOut` · `404` if none yet |
| POST | `/candidate/profile` | bearer, **candidate** | `CandidateProfileCreate` | `201 CandidateProfileOut` · `409` if one exists |
| PUT  | `/candidate/profile` | bearer, **candidate** | `CandidateProfileUpdate` | `200 CandidateProfileOut` · `404` if none yet |
| GET  | `/candidate/profile/{id}` | bearer (any role) | path `id` (UUID) | `200 CandidateProfileOut` · `404` |

Rules:
- The own-profile routes resolve the profile **from the access token** (the
  service looks up `user_id = current_user.id`) — a candidate can never act on
  someone else's profile through these routes.
- `404` on GET/PUT means "no profile yet" → the frontend shows the empty create
  form. `409` on POST means "already created" → the frontend switches to edit.
- `CandidateProfileOut` is the only shape returned; it never exposes anything
  beyond the table's public columns.

### Request → response flow (create)
```
Browser ──POST /candidate/profile {first_name,...}  Authorization: Bearer──► FastAPI
   deps: get_current_user + require_role("candidate")
   router → service.create_profile(db, user_id, data)
        exists? → 409 ; else INSERT candidate_profiles → 201 CandidateProfileOut
◄── 201 {id, user_id, first_name, ..., created_at, updated_at}
```

---

## 6. Frontend architecture & dashboard integration

```
App.jsx (Routes)
  ├─ "/"                   Landing            (public)
  ├─ "/login"              Login              (public)
  ├─ "/register"           Register           (public)
  ├─ "/dashboard"          <RequireAuth><Dashboard/></RequireAuth>          (protected)
  └─ "/candidate/profile"  <RequireAuth><CandidateProfilePage/></RequireAuth> (protected, NEW)

pages/CandidateProfile.jsx   loads the profile, picks create/edit mode, renders the form
components/candidate/CandidateProfileForm.jsx  the controlled form (fields + validation + submit)
services/candidateApi.js     getMyProfile(), createProfile(), updateProfile(), getProfileById()
```

### Navigation (STEP 5)
```
Login  ──►  Dashboard  ──"My Profile" link──►  /candidate/profile
                                                   │
                                       profile exists?  ── yes ─► EDIT mode (form pre-filled)
                                                   └──────────── no  ─► CREATE mode (empty form)
```
- The Dashboard gains a **"My Profile"** button → `navigate("/candidate/profile")`.
- `/candidate/profile` is wrapped in `RequireAuth`, so guests are bounced to
  `/login` (and returned after login via the remembered location — Sprint 2 logic).
- On mount the page calls `getMyProfile()`:
  - **200** → fill the form, show "Edit profile" / "Save".
  - **404** → show the empty form, "Create profile" / "Save".

### One page, two modes (why)
Create and edit share the same fields and the same form. Using one page avoids
duplicating the UI: the only difference is whether submit calls `createProfile`
(POST) or `updateProfile` (PUT), decided by whether a profile already loaded.

---

## 7. Validation (STEP 6) — taught, two layers

Validation happens **twice**, on purpose:

1. **Client-side (View/Controller, fast feedback)** — the form checks before it
   ever calls the API, so the user sees errors instantly.
2. **Server-side (Model/Pydantic, source of truth)** — the backend re-validates,
   because a client can be bypassed. The server is the real gatekeeper.

| Field | Rule | Where enforced |
|-------|------|----------------|
| `first_name` | required, 1–100 chars | client + Pydantic `min_length=1, max_length=100` |
| `last_name` | required, 1–100 chars | client + Pydantic |
| `phone` | optional; if present, matches `^[+]?[0-9 ()-]{7,20}$` | client regex + Pydantic `field_validator` |
| `country` / `city` | optional, ≤100 chars | client + Pydantic `max_length=100` |
| `headline` | optional, ≤200 chars | client + Pydantic `max_length=200` |
| `bio` | optional, ≤2000 chars | client + Pydantic `max_length=2000` |
| `profile_picture_url` | optional, ≤500 chars, http(s) URL | client + Pydantic |

A failed server-side validation returns **`422 Unprocessable Entity`** with a
detail list (FastAPI's default), which the form surfaces above the fields.

---

## 8. Security & authorization notes
- Every `/candidate/*` route requires a valid **access token** (Sprint 2
  `get_current_user`). No token → `401`.
- Own-profile routes also require the **candidate** role (`require_role("candidate")`).
  A recruiter calling them → `403`.
- Ownership is derived from the **token**, never from a client-supplied user id —
  so a candidate cannot edit another candidate's profile via the own-profile routes.
- `GET /candidate/profile/{id}` is intentionally readable by any authenticated
  user (future recruiter view); it still returns only public profile columns.
- Input is validated server-side regardless of client checks (§7).

---

## 9. Prerequisites
- Sprint 2 complete and working (it is): `users` table, JWT auth, a logged-in
  **candidate** account to test with.
- `backend/.env` already has `DATABASE_URL`, `DIRECT_URL`, `SECRET_KEY`.
- No new third-party packages are required — UUID support is built into
  SQLAlchemy 2.0 (`sqlalchemy.Uuid`) and Postgres.

---

## 10. Exit criteria
- [ ] `candidate_profiles` table created via Alembic (one-to-one with `users`)
- [ ] `GET/POST/PUT /candidate/profile` and `GET /candidate/profile/{id}` work
- [ ] Own-profile routes are candidate-only; ownership comes from the token
- [ ] Validation enforced server-side (422 on bad input) and mirrored client-side
- [ ] Dashboard has a working "My Profile" link to a protected profile page
- [ ] Profile page supports **create** (empty) and **edit** (pre-filled) modes
- [ ] Tests pass: create, update, retrieve, validation failure, unauthorized
- [ ] Sprint 3 docs + MVC_MAPPING + screenshots + PDF (with MVC & DB chapters)

---

## 11. Addendum — Candidate Dashboard redesign (professional SaaS)

The original Sprint 3 dashboard was a minimal placeholder (email/role cards + a
"My Profile" link). It has been **redesigned, Stitch-first**, into a professional
SaaS **Candidate Dashboard** so candidates land on a real product home, not a
stub. Full design record: `STITCH_DESIGN.md`.

**Each role now has its own dashboard.** `pages/Dashboard.jsx` became a thin
**role dispatcher** behind the single protected `/dashboard` route: a candidate
is rendered `CandidateDashboard`, a recruiter `RecruiterDashboard` (Sprint 4).

**What the candidate dashboard contains** (all on the approved brand — violet
`#6d28d9`, emerald `#059669`, Inter, rounded-2xl cards):

- **Sidebar / navigation** (desktop) + slide-over drawer & bottom tab bar (mobile)
- **Welcome section** with a "Complete your profile" call-to-action
- **Profile completion card** — 75% circular progress ring + checklist
- **Application status cards** — Applications / In Review / Interviews / Offers
- **Recommended jobs preview** — job cards with AI "% match" badges + Apply
- **Recent activity** timeline + a "Go Premium" upsell
- **CV / profile quick actions** — Upload CV, Edit Profile, Browse Jobs, Update Skills

**New frontend files**

```
pages/CandidateDashboard.jsx              VIEW — the candidate dashboard
pages/Dashboard.jsx                       CONTROLLER — role dispatcher (was placeholder)
components/dashboard/DashboardLayout.jsx  VIEW — shared responsive shell (sidebar/topbar/drawer/bottom-nav)
components/dashboard/DashboardWidgets.jsx VIEW — StatCard, ProgressRing, CompletionCard, QuickActionTile, Card, Avatar
components/dashboard/DashboardIcons.jsx   VIEW — inline SVG icon set (no icon library)
```

**Honest scope.** Dashboard metrics/jobs/activity are presentational placeholders;
`Dashboard` and `My Profile` route for real, while not-yet-built destinations
(My Applications, CV/Documents, Messages, job browsing) are logged no-ops until
their modules ship. The shared `components/dashboard/` shell is reused by the
recruiter dashboard in Sprint 4.
