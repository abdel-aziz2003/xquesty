# Sprint 12 — Folder Structure (Candidate Dashboard & Settings Upgrade)

## Backend (one migration)
```
backend/app/
├── models/candidate.py              EDIT  + gender column
├── schemas/candidate.py             EDIT  + gender; CandidateMeOut/Update,
│                                          EmailChange, PasswordChange,
│                                          CandidateJobOut, RecommendedJobsPage
├── services/candidate_service.py    EDIT  + me_payload / upsert_me / save_avatar /
│                                          change_email / change_password /
│                                          list_recommended_jobs / get_job_for_candidate
│                                          + fallback_avatar
├── routers/candidate.py             EDIT  + 7 /candidate/* endpoints
├── services/dashboard_service.py    (candidate_stats — original sprint)
└── routers/dashboard.py             (GET /dashboard/candidate — original sprint)
backend/alembic/versions/
└── a1c2e3f4d5b6_add_gender_to_candidate_profiles.py   NEW
backend/uploads/avatars/             NEW   uploaded avatars (served at /files/avatars)
backend/check_candidate_settings_api.py   NEW   42/42 end-to-end test (stdlib)
backend/check_dashboard_candidate_api.py        (14/14 — original sprint)
```

## Frontend
```
frontend/
├── public/avatars/
│   ├── candidate-generic.svg        NEW   fallback avatars (gender-based)
│   ├── candidate-male.svg           NEW
│   └── candidate-female.svg         NEW
└── src/
    ├── services/candidateApi.js                 EDIT  getMe/updateMe/uploadAvatar/
    │                                                   changeEmail/changePassword/
    │                                                   getRecommendedJobs/getCandidateJob
    │                                                   + resolveAvatarUrl
    ├── components/dashboard/
    │   ├── candidateChrome.js                    EDIT  trimmed sidebar + routes
    │   ├── DashboardLayout.jsx                   EDIT  + profileMenu prop, hide sidebar logout
    │   ├── DashboardWidgets.jsx                  EDIT  Avatar supports image src
    │   └── CandidateProfileDropdown.jsx          NEW   top-right avatar dropdown
    ├── components/candidate/
    │   ├── AvatarUpload.jsx                       NEW   drag-drop + preview + validation
    │   ├── CandidateProfileSettings.jsx          NEW   My Profile tab
    │   ├── CandidateAccountSettings.jsx          NEW   Account (email) tab
    │   └── CandidateSecuritySettings.jsx         NEW   Security (password) tab
    ├── pages/
    │   ├── CandidateDashboard.jsx                EDIT  new nav + profile dropdown
    │   ├── CandidateSettingsPage.jsx             NEW   /candidate/settings (tabs shell)
    │   ├── CandidateRecommendedJobsPage.jsx      NEW   /recommendations (search)
    │   ├── CandidateJobDetailsPage.jsx           NEW   /candidate/jobs/:id
    │   ├── CandidateApplications.jsx             EDIT  + profile dropdown
    │   ├── CVUpload.jsx                          EDIT  + profile dropdown
    │   ├── InterviewList.jsx                     EDIT  + profile dropdown (candidate)
    │   └── NotificationsPage.jsx                 EDIT  + profile dropdown (candidate)
    └── App.jsx                                   EDIT  + /candidate/settings,
                                                        /candidate/jobs/:id,
                                                        /recommendations -> new page
```

## MVC at a glance
| Layer | Backend | Frontend |
|-------|---------|----------|
| Model | `models/candidate.py`, `schemas/candidate.py`, migration | `services/candidateApi.js`, `context/AuthContext.jsx` |
| View | — | settings pages/tabs, recommended & details pages, `AvatarUpload`, `CandidateProfileDropdown`, shared widgets |
| Controller | `routers/candidate.py`, `services/candidate_service.py` | submit handlers, route guards, `candidateChrome`, fetch effects |
