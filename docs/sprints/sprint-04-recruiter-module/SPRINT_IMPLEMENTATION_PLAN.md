# Sprint 4 — Implementation Plan (Recruiter Module)

Ordered steps. Backend first (so the API exists), then frontend, then testing,
then docs. Mirrors the Sprint 3 plan with the recruiter role and fields.

---

## Phase A — Database & model

### STEP A1 — RecruiterProfile model
`app/models/recruiter.py`: `RecruiterProfile` mapped to `recruiter_profiles` with
`id` (UUID PK), `user_id` (Integer FK → `users.id`, UNIQUE, NOT NULL,
`ondelete="CASCADE"`), `first_name`, `last_name`, `phone`, `position`,
`department`, `bio` (`Text`), `created_at`, `updated_at`.

### STEP A2 — Register the model
- `app/models/__init__.py` += `from app.models.recruiter import RecruiterProfile`.
- `app/models/user.py` += `recruiter_profile = relationship("RecruiterProfile", back_populates="user", uselist=False, cascade="all, delete-orphan")`.

### STEP A3 — Migration
```powershell
cd backend
.\.venv\Scripts\alembic.exe revision --autogenerate -m "create recruiter_profiles table"
.\.venv\Scripts\alembic.exe upgrade head
```
**Verify:** `recruiter_profiles` table + unique `user_id` appear in Supabase.
(Screenshots: `02-recruiter-migration.png`, `01-recruiter-table.png`.)

---

## Phase B — Backend MVC

### STEP B1 — Schemas
`app/schemas/recruiter.py`: `RecruiterProfileCreate` (first/last required),
`RecruiterProfileUpdate` (all optional), `RecruiterProfileOut` (id, user_id,
fields, timestamps); phone `field_validator`, `max_length` per field.

### STEP B2 — Service
`app/services/recruiter_service.py`: `get_profile_by_user`, `create_profile`
(409 if exists), `update_profile` (404 if none, partial apply).

### STEP B3 — Router
`app/routers/recruiter.py` (`prefix="/recruiter"`, `tags=["Recruiter"]`):
`GET/POST/PUT /profile`, all `require_role("recruiter")`. Wire in `main.py`.

### STEP B4 — Smoke test in Swagger
Authorize as a recruiter → POST → GET → PUT.
(Screenshot: `03-create-profile-api.png`.)

---

## Phase C — Frontend MVC + dashboard

### STEP C1 — API client (Model)
`src/services/recruiterApi.js`: import the axios instance from `authApi.js`;
export `getMyProfile()`, `createProfile(data)`, `updateProfile(data)`.

### STEP C2 — Form component (View + handler)
`src/components/recruiter/RecruiterProfileForm.jsx`: controlled inputs for every
field, client validation, `onSubmit` calling `onSave(data)`.

### STEP C3 — Profile page (View)
`src/pages/RecruiterProfile.jsx`: on mount `getMyProfile()`; 200 → edit, 404 →
create; render the form; `onSave` → `createProfile` / `updateProfile`.
(Screenshots: `04-profile-page-empty.png`, `05-profile-page-filled.png`, `06-edit-profile.png`.)

### STEP C4 — Routing + dashboard link
- `App.jsx`: add `<Route path="/recruiter/profile" element={<RequireAuth><RecruiterProfilePage/></RequireAuth>} />`.
- `Dashboard.jsx`: add a **"My Recruiter Profile"** card (recruiter only) →
  `navigate("/recruiter/profile")`.
(Screenshot: `07-dashboard-profile-link.png`.)

---

## Phase D — Validation & testing

### STEP D1 — Validation
Two layers (client + Pydantic). Test phone format and max-length rejections.

### STEP D2 — Tests
`backend/check_recruiter_api.py` records:
1. **Create** (201), 2. **Update** (200, partial), 3. **Retrieve** (GET own),
4. **Validation failures** (missing first_name → 422; bad phone → 422),
5. **Unauthorized** (no token → 401; candidate → 403), + duplicate → 409.

---

## Phase E — Screenshots, report & PDF

### STEP E1 — Screenshots
- MVC **code** shots via `capture_code_screenshots.py` (Sprint 4 jobs added).
- UI/API shots via `capture_screenshots_sprint04.py` (profile empty/filled/edit,
  dashboard link, create API).
- Live `recruiter_profiles` structure rendered from the DB inspector.

### STEP E2 — Report + PDF
- Write `SPRINT_REPORT.md`.
- `python docs/tools/build_pdf.py 4` → `sprint-04-recruiter-module.pdf`
  (Architecture, MVC chapter, Database chapter, files, endpoints, screenshots,
  testing, verification).

## Screenshots planned
`01-recruiter-table.png`, `02-recruiter-migration.png`,
`03-create-profile-api.png`, `04-profile-page-empty.png`,
`05-profile-page-filled.png`, `06-edit-profile.png`,
`07-dashboard-profile-link.png`, `08-mvc-flow-recruiter.png`
(plus rendered MVC code shots for each Model/View/Controller file).

## Confirmed NOT in this sprint
- ❌ Company entity / `company_id` link
- ❌ Jobs, applications, candidate search
