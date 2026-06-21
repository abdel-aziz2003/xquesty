# Sprint 11 — Report (Recruiter Dashboard live stats)

> **Outcome:** The recruiter dashboard now shows **live** numbers from a new
> `GET /dashboard/recruiter` aggregation endpoint. **17/17 API tests pass; build
> clean.** No schema change.

## 1. What shipped
| Capability | How |
|------------|-----|
| Live stat cards | active_jobs / total_applicants / new_applications / positions_filled |
| Live pipeline | counts per application status + recent applicants per stage |
| Live recent applications | latest 8 across the recruiter's jobs (relative time) |
| Company completion | derived from has_company / jobs / applicants / shortlisted |

## 2. Backend
`schemas/dashboard.py`, `services/dashboard_service.py` (`recruiter_stats`),
`routers/dashboard.py` (`GET /dashboard/recruiter`). Aggregates existing tables —
no migration.
![Recruiter Dashboard API](screenshots/02-recruiter-dashboard-api.png)

## 3. Frontend
`services/dashboardApi.js`; `pages/RecruiterDashboard.jsx` fetches and feeds the
approved dashboard layout with live data.
![Stitch — recruiter dashboard](screenshots/09-stitch-recruiter-dashboard-desktop.png)

## 4. Testing
`backend/check_dashboard_recruiter_api.py` — **17/17 passed**: auth (401/403),
empty dashboard zeros, then live counts after creating a company + open job +
application (active_jobs=1, total_applicants=1, new_applications=1, pipeline
Applied=1, recent role/applicant correct). `npm run build` clean.

## 5. Flow
![Recruiter Dashboard flow](screenshots/08-recruiter-dashboard-flow.png)

## 6. Problems & fixes
- **Reuse vs rebuild.** The dashboard was already Stitch-approved; rebuilding into
  brand-new components would risk the approved UI. *Decision:* feed live data into
  the existing approved sections (documented in STITCH_DESIGN / architecture).
- **Pipeline without an "interview" status.** Applications use applied/reviewing/
  shortlisted/accepted/rejected; the pipeline board maps to those (interviews get
  their own module in Sprint 13).

## 7. Verification checklist
- [x] `GET /dashboard/recruiter` aggregates live stats (recruiter-only)
- [x] dashboard renders live stats/pipeline/recent with zero-fallback
- [x] 17/17 API tests; frontend build clean
- [x] docs + Stitch chapter (reused) + MVC + screenshots + PDF

## 8. Notes / deferred
- "Interviews this week" stat becomes real in Sprint 13 (Interviews); matching
  results already exist (Sprint 9) and can be surfaced on the dashboard later.

## Upgrade — Recruiter Dashboard (report)

Profile/Settings/Logout moved into a top-right dropdown; a full settings page
(profile + avatar upload + email + password) was added, mirroring the candidate
Sprint-12 pattern. Verified by `check_upgrade_api.py` (me, avatar upload incl.
non-image rejection, email change with wrong/right password, password change incl.
same-as-current 400, re-login) + original `check_recruiter_api.py` (16/16).
Frontend build + lint clean.

<!-- UPGRADE-RDJA -->
## Migration & environment note (upgrade)

- **Migration `b2d4f6a8c1e3`** — *this* upgrade: `recruiter_profiles.profile_picture_url`
  + `gender`; `job_offers.is_active` (server_default true) + `archived_at`;
  `job_offer_links.regenerated_at`; `archived` added to the job status set.
- **Migration `57d9ab212763`** — added by **concurrent Sprint 17 (admin control
  center)** work, chained *after* `b2d4f6a8c1e3`. The chain is clean and linear
  (`a1c2e3f4d5b6 -> b2d4f6a8c1e3 -> 57d9ab212763`, single head).
- A **stale uvicorn on port 8125** runs an older code snapshot — **ignore it**.
  Always test against a **fresh** server started from the current code (we used 8127).
