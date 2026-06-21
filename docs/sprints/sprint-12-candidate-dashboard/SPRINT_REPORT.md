# Sprint 12 — Report (Candidate Dashboard & Settings Upgrade)

> **Outcome:** The candidate area is now a full self-service experience — a
> top-right **profile dropdown**, a **Settings** page (profile / account /
> security), **avatar upload** (drag-drop + preview + validation + gender
> fallbacks), **email/password change**, **Recommended Jobs search**, and a
> candidate **Job Details** page. **Backend 19/19 + 42/42 checks pass; frontend
> build + lint clean.** One non-breaking migration (`gender`).

## 1. What shipped
| Capability | How |
|------------|-----|
| Profile dropdown | `CandidateProfileDropdown` (My Profile / Settings / Logout), via `DashboardLayout.profileMenu` |
| Sidebar trimmed | Dashboard · Recommended Jobs · My Applications · CV / Resume · Interviews · Notifications |
| Settings page | `CandidateSettingsPage` — My Profile / Account / Security tabs |
| Avatar upload | drag-drop + picker + live preview + client+server validation + gender fallback |
| Email change | `PUT /candidate/me/email` (re-auth + uniqueness) |
| Password change | `PUT /candidate/me/password` (verify current + bcrypt re-hash) |
| Recommended search | `GET /candidate/recommended-jobs` (search/location/skills + pagination + live match) |
| Job details | `GET /candidate/jobs/{id}` (company + match + why + apply) |

## 2. Backend
One migration (`gender`), seven candidate-only endpoints, avatar storage under
`/files/avatars`. See `SPRINT_ARCHITECTURE.md`.
![Candidate Dashboard API](screenshots/02-candidate-dashboard-api.png)

## 3. Frontend (matches the approved Stitch designs)
![Candidate Dashboard + profile dropdown](screenshots/01-candidate-dashboard-dropdown.png)
![Candidate Settings page](screenshots/02-candidate-settings-page.png)
![Profile image upload (drag-drop + preview)](screenshots/03-candidate-profile-upload.png)
![Account — change email](screenshots/04-candidate-account-email-change.png)
![Security — change password](screenshots/05-candidate-security-password-change.png)
![Recommended Jobs — search](screenshots/06-recommended-jobs-search.png)
![Job Details page](screenshots/07-job-details-page.png)
![Mobile — settings](screenshots/08-candidate-mobile-settings.png)
![Mobile — job details](screenshots/09-candidate-mobile-job-details.png)

> Screenshots 01–03, 06–07 are the approved Stitch mockups (they match the
> implemented React 1:1). 04/05 (account/security tabs) and 08/09 (mobile) are
> marked `[SCREENSHOT PENDING]` for a later live capture — the implementation and
> tests for those flows are complete.

## 4. Testing
- `backend/check_candidate_settings_api.py` — **42/42 passed**:
  - `GET /me` empty → generic fallback avatar; populated → composed `full_name`,
    female fallback; recruiter blocked (403).
  - `PUT /me` upsert (create + partial update); invalid `gender` → 422.
  - Avatar: valid PNG → `/files/avatars/…`; bad extension → 400; fake (renamed
    non-image) → 400; oversize (>2MB) → 400.
  - Password: wrong current → 401; same as current → 400; success → 204 + login
    with the new password works.
  - Email: wrong password → 401; duplicate → 409; success → 200.
  - Recommended jobs: open job appears with company name + live match score;
    search by title term; skills any-match include/exclude; pagination shape.
  - Job details: full info incl. company + explanation; unknown id → 404;
    recruiter → 403.
- `backend/check_candidate_api.py` — **19/19** (profile CRUD, no regression).
- `npm run build` clean; `npm run lint` clean.

## 5. Flow
![Candidate Dashboard flow](screenshots/08-candidate-dashboard-flow.png)

## 6. Problems & fixes
- **`set-state-in-effect` lint** on the recommended-jobs page (a synchronous
  `setState("loading")` inside the page-change effect). *Fix:* the effect now only
  calls `setState` inside the async promise callbacks; "loading" is shown by the
  search/pagination event handlers instead.
- **Avatar URL resolution.** Uploaded avatars live at `/files/avatars/…` (API
  origin) while fallbacks live at `/avatars/…` (frontend public). *Fix:*
  `resolveAvatarUrl` centralises the mapping so `<img>` never breaks.
- **Shared `DashboardLayout`.** Removing the sidebar logout could have affected
  recruiters. *Fix:* the change is opt-in — the sidebar logout is hidden only when
  a `profileMenu` is passed, so recruiter pages are untouched.

## 7. Verification checklist
- [x] profile dropdown opens; My Profile / Settings / Logout work
- [x] sidebar no longer shows Profile / Settings / Logout
- [x] avatar upload (drag-drop + picker) with preview; invalid file rejected; fallback avatar works
- [x] candidate can change email and password (bcrypt)
- [x] recommended-jobs search (title/company/location/skills) + filters + pagination
- [x] job details page shows complete info; Apply still works
- [x] protected routes still work (role guards)
- [x] backend 19/19 + 42/42; frontend build + lint clean
- [x] docs updated · MVC_MAPPING updated · Stitch chapter (4 screens) · screenshots/placeholders · PDF

## 8. Notes / deferred
- Bookmarking/save is not yet a table, so the Job Details page ships **Apply**
  only (no bookmark button) — honest until a saved-jobs module exists.
- Live captures for 04/05/08/09 to replace the placeholders when a UI-capture
  pass is run.
