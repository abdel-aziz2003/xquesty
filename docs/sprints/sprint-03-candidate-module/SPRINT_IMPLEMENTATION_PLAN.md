# Sprint 3 — Implementation Plan (Candidate Module)

Ordered steps. Backend first (so the API exists), then frontend (which consumes
it), then validation, testing, docs. **Nothing is coded until this plan and the
decisions in `SPRINT_ARCHITECTURE.md` §2 are approved.**

The phases below map to the requested STEP 2 … STEP 9.

---

## Phase A — Database & model (STEP 2)

### STEP A1 — CandidateProfile model
Create `app/models/candidate.py`: `CandidateProfile` mapped to
`candidate_profiles` with `id` (UUID PK, default `uuid4`), `user_id` (Integer FK
→ `users.id`, UNIQUE, NOT NULL, `ondelete="CASCADE"`), `first_name`,
`last_name`, `phone`, `country`, `city`, `headline`, `bio` (`Text`),
`profile_picture_url`, `created_at`, `updated_at`.

### STEP A2 — Register the model
- `app/models/__init__.py` += `from app.models.candidate import CandidateProfile`
  (so Alembic autogenerate sees the table).
- `app/models/user.py` += one-to-one back-reference
  `candidate_profile = relationship("CandidateProfile", back_populates="user", uselist=False, cascade="all, delete-orphan")`.

### STEP A3 — Migration
```powershell
cd backend
.\.venv\Scripts\alembic.exe revision --autogenerate -m "create candidate_profiles table"
# review the generated file, then:
.\.venv\Scripts\alembic.exe upgrade head
```
**Verify:** `candidate_profiles` table + unique `user_id` appear in Supabase.
(Screenshots: `02-candidate-migration.png`, `01-candidate-table.png`.)

---

## Phase B — Backend MVC (STEP 3)

### STEP B1 — Schemas
`app/schemas/candidate.py`:
- `CandidateProfileBase` — shared fields with lengths/validators.
- `CandidateProfileCreate` — `first_name`, `last_name` required; rest optional.
- `CandidateProfileUpdate` — all fields optional (partial PUT).
- `CandidateProfileOut` — `id` (UUID), `user_id`, all fields, timestamps;
  `from_attributes=True`.
- Phone `field_validator` (regex), `max_length` on each string field.

### STEP B2 — Service
`app/services/candidate_service.py`:
- `get_profile_by_user(db, user_id)` → profile or `None`.
- `get_profile_by_id(db, profile_id)` → profile or `None`.
- `create_profile(db, user_id, data)` → 409 if one exists, else INSERT.
- `update_profile(db, user_id, data)` → 404 if none, else apply provided fields + commit.

### STEP B3 — Router
`app/routers/candidate.py` (`prefix="/candidate"`, `tags=["Candidate"]`):
- `GET /profile` (candidate) → own profile or 404.
- `POST /profile` (candidate) → create, 201 / 409.
- `PUT /profile` (candidate) → update, 200 / 404.
- `GET /profile/{id}` (any authed) → by id, 200 / 404.
Wire in `main.py`: `app.include_router(candidate.router)`.

### STEP B4 — Smoke test in Swagger
Authorize as a candidate → POST → GET → PUT → GET /{id}.
(Screenshot: `03-create-profile-api.png`.)

---

## Phase C — Frontend MVC + dashboard (STEP 4 & STEP 5)

### STEP C1 — API client (Model)
`src/services/candidateApi.js`: import the axios instance from `authApi.js`;
export `getMyProfile()`, `createProfile(data)`, `updateProfile(data)`,
`getProfileById(id)`.

### STEP C2 — Form component (View + handler)
`src/components/candidate/CandidateProfileForm.jsx`: controlled inputs for every
field, client-side validation (required, phone, max lengths), an `onSubmit` that
calls the prop `onSave(data)`; shows field errors and a server-error banner.

### STEP C3 — Profile page (View)
`src/pages/CandidateProfile.jsx`: on mount call `getMyProfile()`; 200 → edit
mode (prefill), 404 → create mode; render `CandidateProfileForm`; `onSave` calls
`createProfile` (create) or `updateProfile` (edit); show a success state.
(Screenshots: `04-profile-page-empty.png`, `05-profile-page-filled.png`, `06-edit-profile.png`.)

### STEP C4 — Routing + dashboard link (STEP 5)
- `App.jsx`: add `<Route path="/candidate/profile" element={<RequireAuth><CandidateProfilePage/></RequireAuth>} />`.
- `Dashboard.jsx`: add a **"My Profile"** button → `navigate("/candidate/profile")`.
(Screenshot: `07-dashboard-profile-link.png`.)

---

## Phase D — Validation & testing (STEP 6 & STEP 7)

### STEP D1 — Validation (STEP 6)
Confirm both layers (see `SPRINT_ARCHITECTURE.md` §7): client checks for instant
feedback; Pydantic re-validates server-side (422 on bad input). Test phone
format and max-length rejections.

### STEP D2 — Tests (STEP 7)
Exercise and record results for:
1. **Create** profile (201).
2. **Update** profile (200, fields change).
3. **Retrieve** profile (GET own + GET /{id}).
4. **Validation failures** (missing first_name → 422; bad phone → 422).
5. **Unauthorized** (no token → 401; recruiter on own-profile route → 403).
Run via Swagger and/or a small script; document in `SPRINT_REPORT.md`.

---

## Phase E — Screenshots, report & PDF (STEP 8 & STEP 9)

### STEP E1 — Screenshots (STEP 8)
- MVC **code** screenshots via `capture_code_screenshots.py` (add the new
  candidate files to its job list).
- UI/API screenshots via a new `capture_screenshots_sprint03.py`
  (profile empty/filled/edit, dashboard link, create API).
- Live Supabase table screenshot captured by hand if needed.

### STEP E2 — Report + PDF (STEP 9)
- Write `SPRINT_REPORT.md` (files, endpoints, validation, testing, problems &
  fixes, verification checklist).
- Register sprint 3 in `docs/tools/build_pdf.py` (`SPRINTS[3]`).
- `python docs/tools/build_pdf.py 3` → `sprint-03-candidate-module.pdf`
  (includes Architecture, MVC chapter, Database chapter, backend/frontend files,
  endpoints, screenshots, testing, verification).

---

## Screenshots planned
`01-candidate-table.png`, `02-candidate-migration.png`,
`03-create-profile-api.png`, `04-profile-page-empty.png`,
`05-profile-page-filled.png`, `06-edit-profile.png`,
`07-dashboard-profile-link.png`, `08-mvc-flow-candidate.png`
(plus rendered MVC code screenshots for each Model/View/Controller file).

## Confirmed NOT in this sprint
- ❌ Real file upload / image hosting (URL string only for now)
- ❌ Recruiter profiles, companies, jobs, applications
- ❌ CV upload / parsing
- ❌ Public (unauthenticated) profile pages
