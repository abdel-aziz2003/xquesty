# MVC Chapter — Sprint 11: Recruiter Dashboard (live stats)

## Overview
| Layer | Files |
|-------|-------|
| **Model** | `schemas/dashboard.py` — frontend `services/dashboardApi.js` |
| **View** | `pages/RecruiterDashboard.jsx` (now data-driven) + shared `components/dashboard/` widgets |
| **Controller** | `routers/dashboard.py`, `services/dashboard_service.py`, `main.py` — frontend dashboard fetch effect |

---

## Model
### `backend/app/schemas/dashboard.py` (NEW)
RecruiterDashboardOut + PipelineStage + RecentApplicationItem (and
CandidateDashboardOut prepared for Sprint 12).
![Model — dashboard schemas](screenshots/13-mvc-model-dashboard-schemas-code.png)

### `frontend/src/services/dashboardApi.js` (NEW)
getRecruiterDashboard / getCandidateDashboard.
![Model — dashboardApi](screenshots/16-mvc-model-dashboardapi-code.png)

---

## View
### `frontend/src/pages/RecruiterDashboard.jsx` (EDIT — live)
Fetches stats on mount; binds stat cards, pipeline, completion, recent list.
![View — recruiter dashboard (live)](screenshots/17-mvc-view-recruiter-dashboard-code.png)
![Stitch — recruiter dashboard](screenshots/09-stitch-recruiter-dashboard-desktop.png)

---

## Controller
### `backend/app/services/dashboard_service.py` (NEW)
`recruiter_stats()` — aggregates jobs/applications/company into the dashboard payload.
![Controller — dashboard service](screenshots/14-mvc-controller-dashboard-service-code.png)

### `backend/app/routers/dashboard.py` (NEW)
`GET /dashboard/recruiter` (recruiter-only).
![Controller — dashboard router](screenshots/15-mvc-controller-dashboard-router-code.png)

---

## Flow
![Recruiter Dashboard flow](screenshots/08-recruiter-dashboard-flow.png)

## Upgrade — MVC additions (Recruiter Dashboard)

| Layer | Files |
|-------|-------|
| **Model** | `models/recruiter.py` (`profile_picture_url`, `gender`), `schemas/recruiter.py` (`RecruiterMeOut/Update`, `EmailChange`, `PasswordChange`, candidate-detail schemas); frontend `services/recruiterApi.js` (getMe/updateMe/uploadAvatar/changeEmail/changePassword/getCandidateDetails/resolveAvatarUrl) |
| **View** | `pages/RecruiterSettingsPage.jsx`, `components/recruiter/AvatarUpload.jsx` + 3 settings tabs, `components/dashboard/RecruiterProfileDropdown.jsx` |
| **Controller** | `services/recruiter_service.py` (me_payload/upsert_me/save_avatar/change_email/change_password), `routers/recruiter.py`, `components/dashboard/recruiterChrome.js` (nav + routes) |
