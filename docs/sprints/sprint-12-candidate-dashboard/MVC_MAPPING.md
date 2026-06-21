# MVC Chapter — Sprint 12: Candidate Dashboard & Settings Upgrade

## Overview
| Layer | Backend | Frontend |
|-------|---------|----------|
| **Model** | `models/candidate.py` (+gender), `schemas/candidate.py` (settings + job shapes), migration `a1c2e3f4d5b6` | `services/candidateApi.js`, `context/AuthContext.jsx` |
| **View** | — | `CandidateSettingsPage` + 3 tab components, `CandidateRecommendedJobsPage`, `CandidateJobDetailsPage`, `AvatarUpload`, `CandidateProfileDropdown`, shared dashboard widgets |
| **Controller** | `routers/candidate.py` (7 endpoints), `services/candidate_service.py` | submit handlers, route guards (`RequireAuth`), `candidateChrome`, fetch effects |

---

## Model

### `backend/app/models/candidate.py` (EDIT)
Adds the nullable `gender` column that drives the fallback avatar.

### `backend/app/schemas/candidate.py` (EDIT)
`gender` added to create/update/out; **new** shapes: `CandidateMeOut` (account +
profile + resolved `avatar_url`), `CandidateMeUpdate` (partial upsert),
`EmailChange`, `PasswordChange`, `CandidateJobOut` (job + company + live match),
`RecommendedJobsPage` (paginated).

### `backend/alembic/versions/a1c2e3f4d5b6_…` (NEW)
`op.add_column('candidate_profiles', gender String(20) nullable)`.

### `frontend/src/services/candidateApi.js` (EDIT — MODEL/API client)
`getMe`, `updateMe`, `uploadAvatar`, `changeEmail`, `changePassword`,
`getRecommendedJobs`, `getCandidateJob`, and `resolveAvatarUrl` (maps `/files/…`
to the API origin and `/avatars/…` to the frontend public asset).

---

## Controller

### `backend/app/routers/candidate.py` (EDIT)
Seven candidate-only routes: `GET/PUT /candidate/me`, `POST /candidate/me/avatar`,
`PUT /candidate/me/email`, `PUT /candidate/me/password`,
`GET /candidate/recommended-jobs`, `GET /candidate/jobs/{job_id}`.

### `backend/app/services/candidate_service.py` (EDIT)
`me_payload`, `upsert_me`, `save_avatar` (type/size/magic-byte validation),
`change_email` (re-auth + uniqueness), `change_password` (verify + bcrypt
re-hash), `list_recommended_jobs` (search/filter/rank/paginate),
`get_job_for_candidate`, `fallback_avatar`.

### `frontend` controllers
`components/dashboard/candidateChrome.js` (nav + route map),
`CandidateProfileDropdown.jsx` (logout + navigation), the settings tab submit
handlers, the recommended-jobs search handler, and `RequireAuth` route guards.

![Controller — candidate router (reused dashboard router shot)](screenshots/14-mvc-controller-dashboard-router-code.png)

---

## View

### `frontend/src/pages/CandidateSettingsPage.jsx` (NEW)
Three-tab shell (My Profile / Account / Security) loading `GET /candidate/me`.

### `frontend/src/components/candidate/*` (NEW)
`AvatarUpload` (drag-drop + picker + preview + validation + gender fallback),
`CandidateProfileSettings`, `CandidateAccountSettings`, `CandidateSecuritySettings`.

### `frontend/src/pages/CandidateRecommendedJobsPage.jsx` (NEW)
Search bar + location/skills filters + paginated match cards.

### `frontend/src/pages/CandidateJobDetailsPage.jsx` (NEW)
Header (logo, match badge, Apply), "why this matches you", description,
requirements, Overview sidebar.

### `frontend/src/components/dashboard/CandidateProfileDropdown.jsx` (NEW)
Top-right avatar + dropdown (My Profile / Settings / Logout).

### `frontend/src/pages/CandidateDashboard.jsx` (EDIT)
New trimmed sidebar + profile dropdown; live stats unchanged.
![View — candidate dashboard (live)](screenshots/15-mvc-view-candidate-dashboard-code.png)

---

## Screens (Stitch designs map 1:1 to the React views)
![Dashboard + profile dropdown](screenshots/01-candidate-dashboard-dropdown.png)
![Settings page](screenshots/02-candidate-settings-page.png)
![Recommended Jobs search](screenshots/06-recommended-jobs-search.png)
![Job Details](screenshots/07-job-details-page.png)

## Flow
![Candidate Dashboard flow](screenshots/08-candidate-dashboard-flow.png)
