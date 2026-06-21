# Sprint 11 — Folder Structure (Recruiter Dashboard live stats)

## Backend (no migration)
```
backend/app/
├── main.py                          EDIT  include dashboard router
├── schemas/dashboard.py             NEW   RecruiterDashboardOut (+ CandidateDashboardOut for S12)
├── services/dashboard_service.py    NEW   recruiter_stats() aggregation
└── routers/dashboard.py             NEW   GET /dashboard/recruiter
backend/check_dashboard_recruiter_api.py   NEW   end-to-end test (stdlib)
```

## Frontend
```
frontend/src/
├── services/dashboardApi.js         NEW   getRecruiterDashboard / getCandidateDashboard
└── pages/RecruiterDashboard.jsx     EDIT  fetch live stats; feed cards/pipeline/recent/completion
```

## MVC at a glance
| Layer | Backend | Frontend |
|-------|---------|----------|
| Model | `schemas/dashboard.py` | `services/dashboardApi.js` |
| View | — | `pages/RecruiterDashboard.jsx` (live), shared widgets |
| Controller | `routers/dashboard.py`, `services/dashboard_service.py`, `main.py` | dashboard fetch effect |

## Upgrade — files touched (Recruiter Dashboard)

```
backend/app/models/recruiter.py      profile_picture_url + gender
backend/app/schemas/recruiter.py     RecruiterMeOut/Update, EmailChange, PasswordChange, candidate detail
backend/app/services/recruiter_service.py  me_payload, upsert_me, save_avatar, change_email/password
backend/app/routers/recruiter.py     /me, /me/avatar, /me/email, /me/password, /candidates/{id}
frontend/src/components/dashboard/RecruiterProfileDropdown.jsx  (NEW)
frontend/src/components/dashboard/recruiterChrome.js           (new sidebar + routes)
frontend/src/pages/RecruiterSettingsPage.jsx                  (NEW)
frontend/src/components/recruiter/AvatarUpload.jsx            (NEW)
frontend/src/components/recruiter/RecruiterProfileSettings.jsx / AccountSettings / SecuritySettings (NEW)
frontend/public/avatars/recruiter-*.svg                        (NEW fallbacks)
```
