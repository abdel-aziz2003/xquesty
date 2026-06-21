# Sprint 12 — Architecture (Candidate Dashboard & Settings Upgrade)

> **Original goal:** replace the candidate dashboard's placeholder numbers with
> live data via `GET /dashboard/candidate`.
>
> **Upgrade goal:** give the candidate a real self-service area — a top-right
> **profile dropdown**, a **Settings** page (profile / account / security),
> **avatar upload**, **email/password change**, **Recommended Jobs search**, and a
> candidate **Job Details** page.

**Builds on:** Sprint 3 (candidate profile), 7 (applications), 8 (CVs), 9
(matching), 11 (dashboards), and the dashboards-redesign (approved dashboard UI).

## 1. Schema change (one migration)
`a1c2e3f4d5b6` adds a **nullable** `gender VARCHAR(20)` to `candidate_profiles`.
It is optional (never required to save) and selects the fallback avatar
(male / female / generic). Adding a nullable column to a populated table needs no
`server_default`. Down-revision `6e3bd8c7df68`.

## 2. Backend — self-service `/candidate/*` endpoints
All candidate-only (`require_role("candidate")`). They edit data across **two**
tables — the profile (`candidate_profiles`) and the account (`users`).

```
routers/candidate.py
  GET  /candidate/me               -> candidate_service.me_payload()      account+profile
  PUT  /candidate/me               -> candidate_service.upsert_me()       create-or-update profile
  POST /candidate/me/avatar        -> candidate_service.save_avatar()     validate + store image
  PUT  /candidate/me/email         -> candidate_service.change_email()    re-auth + uniqueness
  PUT  /candidate/me/password      -> candidate_service.change_password() verify current + re-hash
  GET  /candidate/recommended-jobs -> candidate_service.list_recommended_jobs()
  GET  /candidate/jobs/{job_id}    -> candidate_service.get_job_for_candidate()
```

### Avatar storage & validation
Images are written under `backend/uploads/avatars/` and served read-only at
`/files/avatars/<uuid>.<ext>` (the same StaticFiles mount used for CVs). The
service enforces: extension in `{.png,.jpg,.jpeg,.webp}`, size `<= 2MB`, non-empty,
**and magic-byte signature** (PNG `89 50 4E 47`, JPEG `FF D8 FF`, WEBP `RIFF…WEBP`)
so a renamed non-image is rejected. A previous uploaded avatar is best-effort
deleted on replace.

### Email / password security
- **Email change** requires the current password (re-auth) and rejects an email
  already in use (409) or unchanged (400).
- **Password change** verifies the current password, rejects reusing the same
  password (400), and stores a fresh **bcrypt** hash. The new password keeps the
  registration rule (`min_length=8`).

### Recommended jobs (search + live match)
`list_recommended_jobs` queries **open** jobs joined to their company, applies the
`search` term (title / description / location / company name / skills), the
`location` filter, and the `skills` any-match filter, then computes a **live match
score** for each job from the candidate's latest CV (reusing
`matching_service.compute_scores`), sorts best-match-first, and paginates
(`page`, `limit<=50`). Each item carries company name/logo, the score, the matched
skills, the "why" explanation, and an `already_applied` flag.

### Job details
`get_job_for_candidate` returns the full job + company (name, logo, website,
location, description) + the live match score + matched skills + explanation +
`already_applied`.

## 3. API
![Candidate Dashboard API](screenshots/02-candidate-dashboard-api.png)

`GET /dashboard/candidate` (original) → `{ total_applications, in_review,
interviews, offers, cv_count, profile_complete, recommendation_count,
top_match_score, recent_applications[] }`.

## 4. Frontend
- **Sidebar** (`candidateChrome.candidateNav`) — Dashboard · Recommended Jobs · My
  Applications · CV / Resume · Interviews · Notifications. Profile/Settings/Logout
  **removed**.
- **Profile dropdown** (`CandidateProfileDropdown`) — self-contained avatar +
  dropdown (My Profile / Settings / Logout). Passed to `DashboardLayout` via the
  new `profileMenu` prop, which also hides the sidebar logout.
- **Settings** (`CandidateSettingsPage`) — three tabs:
  `CandidateProfileSettings` (form + `AvatarUpload`), `CandidateAccountSettings`
  (email), `CandidateSecuritySettings` (password).
- **AvatarUpload** — drag-and-drop + picker + live preview + client validation +
  gender-based fallback.
- **Recommended Jobs** (`CandidateRecommendedJobsPage`) — search bar + filters +
  paginated match cards → candidate Job Details.
- **Job Details** (`CandidateJobDetailsPage`) — header (logo, title, match badge,
  Apply), "why this matches you", description, requirements, Overview sidebar.

## 5. Exit criteria
- [x] `gender` migration applied (nullable; non-breaking)
- [x] 7 candidate-only endpoints (me / avatar / email / password / recommended / details)
- [x] avatar upload validates type + size + magic bytes; gender fallbacks
- [x] sidebar trimmed; profile dropdown owns My Profile / Settings / Logout
- [x] recommended-jobs search + filters + pagination; job details page
- [x] 19/19 + 42/42 backend checks; frontend build + lint clean
- [x] docs + 4 new Stitch screens + MVC + screenshots + PDF
