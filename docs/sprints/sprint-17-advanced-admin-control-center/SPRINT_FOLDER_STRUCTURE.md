# Sprint 17 — Folder Structure (planned)

## Backend
```
backend/app/
├── main.py                              EDIT  include 5 new admin routers; ensure /files/avatars
├── core/crypto.py                       NEW   Fernet helpers (encrypt/decrypt/mask) from SECRET_KEY
├── models/
│   ├── __init__.py                      EDIT  import AdminProfile, ApiKey
│   ├── admin_profile.py                 NEW   AdminProfile ORM
│   ├── api_key.py                       NEW   ApiKey ORM
│   ├── user.py                          EDIT  disabled_at, disabled_reason
│   └── candidate.py                     EDIT  gender
├── schemas/
│   ├── admin_user.py                    NEW   UserAdminDetail, UserCreate/Update, PasswordReset, StatusUpdate
│   ├── admin_profile.py                 NEW   AdminProfileOut/Update, PasswordChange
│   ├── api_key.py                       NEW   ApiKeyOut(masked), ApiKeyCreate/Update
│   ├── admin_job.py                     NEW   AdminJobDetail (+applicants/matching)
│   └── admin_matching.py                NEW   MatchingRecordOut
├── services/
│   ├── admin_user_service.py            NEW   list/get/create/update/status/password/delete (non-admin)
│   ├── admin_admin_user_service.py      NEW   admin-users CRUD + self-protection
│   ├── admin_profile_service.py         NEW   my profile, password, avatar
│   ├── admin_job_service.py             NEW   jobs CRUD + applicants + matching
│   ├── admin_company_service.py         NEW   companies CRUD + jobs/applications/matching
│   ├── admin_matching_service.py        NEW   matching records + filters
│   └── api_key_service.py               NEW   CRUD + encrypt/mask + get_active_key
└── routers/
    ├── admin_users.py                   NEW   /admin/users + /admin/admin-users
    ├── admin_settings.py                NEW   /admin/me/* + /admin/settings/api-keys
    ├── admin_jobs.py                    NEW   /admin/jobs/*
    ├── admin_companies.py               NEW   /admin/companies/*
    └── admin_matching.py               NEW   /admin/matching-records
alembic/versions/                         NEW   3 migrations (admin_profiles, api_keys, user/candidate)
backend/uploads/avatars/                  NEW   uploaded avatar files (served at /files/avatars)
backend/check_admin_cc_api.py             NEW   end-to-end test for the whole control center
backend/check_admin_api.py                EDIT  /admin/users now excludes admins
```

## Frontend
```
frontend/src/
├── App.jsx                              EDIT  routes: /admin/users, /candidates, /recruiters,
│                                              /admin/jobs, /admin/jobs/:id, /admin/companies,
│                                              /admin/companies/:id, /admin/matching,
│                                              /admin/settings/* (profile, admin-users, api-keys, security)
├── assets/avatars/                      NEW   admin/recruiter/candidate-male/-female/-generic .svg
├── utils/avatars.js                     NEW   pick avatar by (role, gender, avatar_path)
├── services/
│   ├── adminApi.js                      EDIT  add search/detail/CRUD calls
│   ├── adminUsersApi.js                 NEW   users + admin-users
│   ├── adminProfileApi.js               NEW   me/profile, password, avatar
│   ├── adminJobsApi.js                  NEW   jobs + applicants + matching
│   ├── adminCompaniesApi.js             NEW   companies + jobs/applications/matching
│   ├── adminMatchingApi.js              NEW   matching records
│   └── apiKeysApi.js                    NEW   api keys
├── components/
│   ├── dashboard/adminChrome.js         EDIT  new sidebar (remove Settings); add settings nav config
│   ├── dashboard/DashboardLayout.jsx    EDIT  use ProfileDropdown (admin) in top bar
│   ├── dashboard/ProfileDropdown.jsx    NEW   My Profile / Settings / Logout
│   ├── admin/AvatarUpload.jsx           NEW   file + drag/drop + preview
│   ├── admin/AdminUserEditModal.jsx     NEW   edit user / password / status / delete
│   └── admin/AdminSettingsLayout.jsx    NEW   secondary settings sidebar layout
└── pages/admin/
    ├── AdminUsersPage.jsx               NEW   (replaces AdminUsers; filters + search)
    ├── AdminProfilePage.jsx             NEW
    ├── AdminUsersSettingsPage.jsx       NEW   admin-users management
    ├── AdminApiKeysPage.jsx             NEW
    ├── AdminSecurityPage.jsx            NEW   own password
    ├── AdminJobsPage.jsx                NEW   (replaces AdminJobs; filters + actions)
    ├── AdminJobDetailsPage.jsx          NEW   info + applicants + matching
    ├── AdminCompaniesPage.jsx           NEW   (replaces AdminCompanies)
    ├── AdminCompanyDetailsPage.jsx      NEW   jobs + applications + matching
    └── AdminMatchingRecordsPage.jsx     NEW
```

## Docs
```
docs/sprints/sprint-17-advanced-admin-control-center/  (this folder)
docs/README.md, docs/architecture/{PROJECT,API,DATABASE,FOLDER_STRUCTURE}_ARCHITECTURE.md   EDIT
docs/tools/{capture_code_screenshots,capture_db_tables,build_pdf}.py                          EDIT
```
