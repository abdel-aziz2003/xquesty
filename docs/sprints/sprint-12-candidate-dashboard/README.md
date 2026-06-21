# Sprint 12 — Candidate Dashboard & Settings Upgrade (index)

Sprint 12 originally wired the (Stitch-approved) candidate dashboard to **live
data** (`GET /dashboard/candidate`). This **upgrade** turns the candidate area
into a full self-service experience:

- **Profile dropdown** (top-right avatar): My Profile · Settings · Logout — moved
  OUT of the sidebar. The sidebar now focuses on core work:
  Dashboard · Recommended Jobs · My Applications · CV / Resume · Interviews · Notifications.
- **Candidate Settings page** with three tabs — **My Profile**, **Account**,
  **Security**.
- **Profile image upload** — drag-and-drop **and** file picker, live preview,
  client + server validation, gender-based fallback avatars (no URL-only input).
- **Account email change** and **Security password change** (bcrypt-hashed).
- **Recommended Jobs search** — search by title / company / location / skills /
  description, with location & skills filters and pagination.
- **Candidate Job Details page** — full job + company + live match score + "why
  this matches you" + Apply.

## New backend endpoints (all candidate-only)
```
GET  /candidate/me                 account + profile (settings page)
PUT  /candidate/me                 upsert profile fields
POST /candidate/me/avatar          upload picture (PNG/JPG/JPEG/WEBP, <=2MB)
PUT  /candidate/me/email           change login email (re-auth)
PUT  /candidate/me/password        change password (bcrypt)
GET  /candidate/recommended-jobs   search/location/skills + page/limit
GET  /candidate/jobs/{job_id}      full candidate-facing job details
```
Plus the existing `GET /dashboard/candidate` (live stats) from the original sprint.

## Schema change
One migration `a1c2e3f4d5b6` — adds a **nullable `gender`** column to
`candidate_profiles` (drives the fallback avatar). Down-revision `6e3bd8c7df68`.

## Documents
- `SPRINT_ARCHITECTURE.md` · `SPRINT_FOLDER_STRUCTURE.md` · `SPRINT_IMPLEMENTATION_PLAN.md`
- `STITCH_DESIGN.md` (4 new Stitch screens) · `MVC_MAPPING.md` · `SPRINT_REPORT.md`
- `sprint-12-candidate-dashboard.pdf`

## Tests
- `backend/check_candidate_api.py` — **19/19** (profile CRUD, unchanged).
- `backend/check_candidate_settings_api.py` — **42/42** (me, avatar, email,
  password, recommended-jobs, job details).
- `npm run build` + `npm run lint` clean.

## Rebuild
```
backend\.venv\Scripts\python.exe -m alembic upgrade head
backend\.venv\Scripts\python.exe backend\check_candidate_settings_api.py http://127.0.0.1:8125
docs\tools\build_pdf.py 12
```
