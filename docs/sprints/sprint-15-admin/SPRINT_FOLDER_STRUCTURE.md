# Sprint 15 — Folder Structure (Admin Panel)

## Backend (no migration)
```
backend/app/
├── main.py                       EDIT  include admin router
├── schemas/admin.py              NEW   AdminStatsOut / UserAdminOut / CompanyAdminOut / UserStatusUpdate
├── services/admin_service.py     NEW   stats / list_users / set_user_status / list_jobs / list_companies
└── routers/admin.py              NEW   /admin endpoints (require_role admin)
backend/seed_admin.py             NEW   idempotent admin seeding (self-register blocked)
backend/check_admin_api.py        NEW   end-to-end test (stdlib)
```

## Frontend
```
frontend/src/
├── App.jsx                       EDIT  routes /admin/users, /admin/jobs, /admin/companies
├── pages/
│   ├── Dashboard.jsx             EDIT  dispatch admin -> AdminDashboard
│   ├── AdminDashboard.jsx        NEW   stats + recent users + health
│   ├── AdminUsers.jsx            NEW   users table + filter + enable/disable
│   ├── AdminJobs.jsx             NEW   all jobs
│   └── AdminCompanies.jsx        NEW   all companies
├── components/dashboard/adminChrome.js   NEW  admin nav config
└── services/adminApi.js          NEW   admin API client
```

## MVC at a glance
| Layer | Backend | Frontend |
|-------|---------|----------|
| Model | `schemas/admin.py` | `services/adminApi.js` |
| View | — | `AdminDashboard/Users/Jobs/Companies.jsx` |
| Controller | `routers/admin.py`, `services/admin_service.py`, `main.py`, `seed_admin.py` | `adminChrome.js`, `Dashboard.jsx` dispatch |
