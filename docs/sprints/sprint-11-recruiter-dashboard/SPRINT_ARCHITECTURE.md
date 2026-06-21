# Sprint 11 — Architecture (Recruiter Dashboard live stats)

> **Goal:** Replace the recruiter dashboard's placeholder numbers with real,
> aggregated data via `GET /dashboard/recruiter`. No new table — pure read/aggregate
> over jobs, applications, company.

**Builds on:** Sprint 6 (jobs), Sprint 7 (applications), Sprint 5 (company), and
the dashboards-redesign (the approved recruiter dashboard UI).

## 1. No schema change
This sprint adds **no migration**. It aggregates existing tables.

## 2. Backend layered design
```
routers/dashboard.py  GET /dashboard/recruiter (require_role recruiter)
  -> services/dashboard_service.recruiter_stats()
       jobs = JobOffer where recruiter_id = me
       apps = Application where job_offer_id in job_ids
       counts by status + recent[:8] + company presence
  shaped by schemas/dashboard.RecruiterDashboardOut
```

## 3. API
![Recruiter Dashboard API](screenshots/02-recruiter-dashboard-api.png)

`GET /dashboard/recruiter` → `{ active_jobs, total_jobs, total_applicants,
new_applications, shortlisted, positions_filled, has_company,
pipeline:[{stage,count}], recent_applications:[{id,applicant,role,status,created_at}] }`.

- `active_jobs` = jobs with status `open`; `new_applications` = applications with
  status `applied`; `positions_filled` = `accepted`; pipeline = counts per status;
  `recent_applications` = latest 8 across the recruiter's jobs (applicant =
  candidate email or public applicant email).

## 4. Frontend
`pages/RecruiterDashboard.jsx` now fetches `getRecruiterDashboard()` on mount and
feeds:
- the 4 **stat cards** (Active Jobs / Total Applicants / New Applications / Positions Filled),
- the **Candidate Pipeline** columns (counts + recent applicants per status),
- the **Company Profile Completion** card (derived from has_company / jobs / applicants),
- the **Recent Applications** panel (live, with relative time).
Graceful fallback to zeros while loading/empty. (`services/dashboardApi.js` is the
Model.)

## 5. Mapping to the roadmap's listed components
The roadmap lists RecruiterStatsCards / CandidatePipelinePreview /
RecentApplicationsTable. These are the existing sections of the approved
`RecruiterDashboard` (built on the shared `StatCard`, `Card`, `Avatar` widgets);
this sprint feeds them live data rather than rebuilding the approved UI.

## 6. Exit criteria
- [x] `GET /dashboard/recruiter` aggregates live stats (recruiter-only)
- [x] dashboard renders live stats/pipeline/recent (fallback to zeros)
- [x] 17/17 API tests; frontend builds clean
- [x] docs + Stitch chapter (reused design) + MVC + screenshots + PDF

## Upgrade — Profile dropdown, settings & avatar upload

- **Sidebar focus + profile dropdown.** Profile, Settings and Logout moved out of
  the recruiter sidebar into a top-right avatar **dropdown**
  (`RecruiterProfileDropdown`). The sidebar is now: Dashboard, My Company, Job
  Offers, Applications, Candidates, Matching, Interviews, Notifications.
- **Settings page** (`/recruiter/settings`) with three tabs — **My Profile**
  (name, position, department, phone, gender, bio + avatar), **Account** (email),
  **Security** (password). Mirrors the candidate Sprint-12 settings pattern.
- **Avatar upload** (drag-drop + click, live preview, client + server validation)
  stored under `uploads/avatars/`, served at `/files`. New columns
  `recruiter_profiles.profile_picture_url` + `gender`; fallback recruiter avatars.
- **Endpoints**: `GET/PUT /recruiter/me`, `POST /recruiter/me/avatar`,
  `PUT /recruiter/me/email`, `PUT /recruiter/me/password` (bcrypt; current-password
  re-auth for email/password).
