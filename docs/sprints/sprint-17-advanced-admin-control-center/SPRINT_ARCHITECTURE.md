# Sprint 17 — Architecture (Advanced Admin Control Center)

> Upgrades the Sprint 15 admin panel into a full control center. **Additive and
> non-breaking:** candidate/recruiter functionality is untouched; existing
> `/admin/*` endpoints are extended (one behavior change — see §2.1).

**Builds on:** Sprint 2 (roles, `require_role`, JWT), Sprint 15 (admin panel),
Sprint 8/16 (`/files` StaticFiles already mounted for uploads).

---

## 1. Database changes (3 migrations, all additive)

### 1.1 New table `admin_profiles`
Admins currently have no profile row, and `users` has no name field — so the
admin's editable profile lives here (mirrors candidate/recruiter profile pattern).

| Column | Type | Notes |
|--------|------|-------|
| `id` | UUID | PK |
| `user_id` | Integer | FK→users.id, **UNIQUE**, CASCADE, indexed (one per admin) |
| `full_name` | String(150) | nullable |
| `avatar_path` | String(300) | nullable — relative path under `/files/avatars/…` |
| `gender` | String(20) | nullable — `male`/`female`/`other` (avatar fallback) |
| `phone` | String(40) | nullable |
| `created_at` / `updated_at` | DateTime(tz) | audit |

### 1.2 New table `api_keys`
Stores provider API keys (e.g. OpenAI) for the AI features. The full key is
**encrypted at rest** and **never returned**; only a masked form is shown.

| Column | Type | Notes |
|--------|------|-------|
| `id` | UUID | PK |
| `provider` | String(40) | e.g. `openai` (one active key per provider) |
| `encrypted_key` | Text | Fernet-encrypted secret (see §5.2) |
| `masked_key` | String(40) | display only, e.g. `sk-****abcd` |
| `is_active` | Boolean | default true |
| `created_at` / `updated_at` | DateTime(tz) | audit |

### 1.3 Extend `users` + `candidate_profiles` (avatar/status)
- `users`: add `disabled_at` (DateTime, nullable) and `disabled_reason`
  (String(200), nullable). `is_active` already exists (Sprint 2) — reused.
- `candidate_profiles`: add `gender` (String(20), nullable) for gender-based
  avatar fallback. (Candidate already has `profile_picture_url`; recruiter avatar
  is optional and out of scope here.)

> **Migration safety:** all new columns are nullable / have defaults → safe on the
> populated Supabase DB (the Sprint 10 NOT-NULL lesson is respected). Three
> migrations: `admin_profiles`, `api_keys`, `users+candidate fields`.

---

## 2. Backend API (new router group `/admin/...`, role=admin)

All endpoints require `require_role("admin")` and an **active** admin. New routers
are split by concern; existing `routers/admin.py` keeps stats and adds nothing new.

### 2.1 Users (non-admin only) — `routers/admin_users.py`
| Method | Path | Notes |
|--------|------|-------|
| GET | `/admin/users` | **CHANGED**: now excludes `role=admin`; supports `?role=candidate|recruiter`, `?q=` (name/email/headline) |
| GET | `/admin/users/{id}` | full detail (profile, headline, status) |
| POST | `/admin/users` | create candidate/recruiter (admin cannot create admins here) |
| PUT | `/admin/users/{id}` | edit email + profile fields |
| PUT | `/admin/users/{id}/status` | enable/disable (sets `disabled_at`/reason) |
| PUT | `/admin/users/{id}/password` | reset password (hashed) |
| DELETE | `/admin/users/{id}` | delete + cascade (profiles/applications/cvs) |

> **Behavior change:** the Sprint 15 `/admin/users` returned *all* users; now it
> returns **non-admins only**. The admin-cards on the dashboard and the admin test
> are updated accordingly (admins counted via stats, listed via §2.2).

### 2.2 Admin users — `routers/admin_users.py` (admin-users group)
| Method | Path | Notes |
|--------|------|-------|
| GET | `/admin/admin-users` | list role=admin only |
| POST | `/admin/admin-users` | create a new admin |
| PUT | `/admin/admin-users/{id}` | edit name/email |
| PUT | `/admin/admin-users/{id}/status` | enable/disable (**not self**) |
| DELETE | `/admin/admin-users/{id}` | delete (**not self**) |

Rules: cannot disable/delete your **own** account; cannot edit your **own**
password here (use My Profile / Security).

### 2.3 Admin profile — `routers/admin_settings.py`
| Method | Path | Notes |
|--------|------|-------|
| GET | `/admin/me/profile` | my admin profile (auto-creates an empty row) |
| PUT | `/admin/me/profile` | edit full_name/email/gender/phone |
| PUT | `/admin/me/password` | change own password (verify current → hash new) |
| POST | `/admin/me/avatar` | multipart upload → stores under `/files/avatars/` |

### 2.4 Jobs — `routers/admin_jobs.py`
`GET /admin/jobs` (search `?q=`, filter `?status=&company_id=&recruiter_id=`),
`GET/PUT/DELETE /admin/jobs/{id}`, `GET /admin/jobs/{id}/applications`,
`GET /admin/jobs/{id}/matching`.

### 2.5 Companies — `routers/admin_companies.py`
`GET /admin/companies` (`?q=`), `GET/PUT/DELETE /admin/companies/{id}`,
`GET /admin/companies/{id}/jobs`, `/applications`, `/matching`.

### 2.6 Matching records — `routers/admin_matching.py`
`GET /admin/matching-records` with filters `?min_score=&max_score=&company_id=&job_id=&candidate_id=&recruiter_id=` →
each row joins candidate + job + company + sub-scores + explanation + created_at.

### 2.7 API keys — `routers/admin_settings.py` (api-keys group)
`GET /admin/settings/api-keys` (masked only), `POST` (create/replace),
`PUT /{id}` (rotate), `DELETE /{id}`. Full key never leaves the server.

> ~30 new endpoints. They mount alongside the existing 43 (Sprint 16).

---

## 3. Frontend architecture

### 3.1 Two layouts
- **Admin shell** (existing `DashboardLayout` + new `adminChrome` nav) — for
  Dashboard/Users/Candidates/Recruiters/Companies/Jobs/Applications/Matching/API Keys.
- **Settings layout** (`AdminSettingsLayout.jsx`) — its own **secondary sidebar**
  (My Profile · Admin Users · API Keys · Security), visually distinct (back-to-
  dashboard link at top). Reached from the profile dropdown → Settings.

### 3.2 Profile dropdown (`ProfileDropdown.jsx`)
Replaces the static avatar in the top bar. Click avatar → menu: **My Profile**,
**Settings**, **Logout**. Used across the admin shell. Built into `DashboardLayout`
top bar (admin) so it shows on every admin page.

### 3.3 Sidebar change (`adminChrome.js`)
Remove **Settings**; final nav = Dashboard, Users, Candidates, Recruiters,
Companies, Jobs, Applications, Matching Records, API Keys. (Candidates/Recruiters
are Users pre-filtered by role.)

### 3.4 Avatar system (`AvatarUpload.jsx` + `utils/avatars.js`)
- Upload via **file select** *and* **drag-and-drop**, with **preview** before save.
- On save → `POST /admin/me/avatar` (multipart). Served from `/files/avatars/…`.
- Fallbacks (no upload) = **local static assets** in
  `frontend/src/assets/avatars/`: `admin.svg`, `recruiter.svg`,
  `candidate-male.svg`, `candidate-female.svg`, `candidate-generic.svg`.
  `utils/avatars.js` picks by `(role, gender, avatar_path)`. **No URLs required.**

### 3.5 Pages (Views)
`AdminUsersPage` (filters All/Candidates/Recruiters + search by name/email/headline),
`AdminUserEditModal`, `AdminProfilePage`, `AdminUsersSettingsPage` (admin-users mgmt),
`AdminApiKeysPage`, `AdminSecurityPage`, `AdminJobsPage`, `AdminJobDetailsPage`
(info + company + recruiter + applicants + matching), `AdminCompaniesPage`,
`AdminCompanyDetailsPage`, `AdminMatchingRecordsPage`.

---

## 4. Avatar & static assets
Uploaded avatars: `backend/uploads/avatars/<uuid>.<ext>` → served at
`/files/avatars/<uuid>.<ext>`. Validation: image mime + size cap (e.g. 2 MB).
Static fallbacks shipped in the frontend bundle (SVG, themable, tiny).

---

## 5. Security

### 5.1 Access control
Every `/admin/*` endpoint behind `require_role("admin")`. Self-protection: cannot
disable/delete your own account; own password only via My Profile/Security.
Deletes are **confirmed in the UI** and cascade safely (DB CASCADE + service
checks). Passwords always hashed (`core/security.hash_password`).

### 5.2 API key handling
- Encrypt at rest with **Fernet** (`cryptography`), key derived from `SECRET_KEY`
  (`base64(SHA256(SECRET_KEY))`). Store `encrypted_key` + `masked_key`.
- **Never** return the full key to the frontend after save — only `masked_key`.
- A server-side `get_active_key(provider)` decrypts for internal AI use only.
- **Documented limitation:** if `cryptography` is unavailable in the target env,
  the implementation will fall back to storing only the masked key + a clear
  "encryption unavailable — set up cryptography" flag, and AI features stay
  disabled rather than storing plaintext. (Decided at implementation; preferred
  path is Fernet.)

### 5.3 Non-regression
No candidate/recruiter route changes. The only existing-endpoint change is
`/admin/users` now excludes admins (covered by updated tests).

---

## 6. Open decisions for approval
1. **`admin_profiles` table** for admin name/avatar/gender/phone (vs adding
   `full_name` to `users`). → *Recommended: separate table (pattern-consistent).*
2. **Avatar storage** = local `/files/avatars` now (object storage later). OK?
3. **API-key encryption** = Fernet via `SECRET_KEY`; AI features disabled if
   `cryptography` missing (no plaintext). OK?
4. **`/admin/users` excludes admins** (behavior change) — admins only in
   Settings → Admin Users. OK?
5. **Candidates/Recruiters sidebar items** = the Users page pre-filtered by role
   (not separate endpoints). OK?

## 7. Exit criteria (full sprint)
- [ ] 3 migrations applied (admin_profiles, api_keys, user/candidate fields)
- [ ] ~30 admin endpoints (users, admin-users, profile, jobs, companies, matching, api-keys)
- [ ] settings layout + profile dropdown + avatar upload + all admin pages (Stitch-designed)
- [ ] API keys encrypted + masked, never returned in full
- [ ] admins excluded from Users; self-delete/disable blocked
- [ ] backend tests green; frontend build clean; responsive
- [ ] MVC docs + screenshots + PDF; global architecture docs updated
