# MVC Chapter — Sprint 15: Admin Panel

## Overview
| Layer | Files |
|-------|-------|
| **Model** | `schemas/admin.py` — frontend `services/adminApi.js` |
| **View** | `pages/AdminDashboard.jsx`, `AdminUsers.jsx`, `AdminJobs.jsx`, `AdminCompanies.jsx` |
| **Controller** | `routers/admin.py`, `services/admin_service.py`, `main.py`, `seed_admin.py` — frontend `adminChrome.js`, `Dashboard.jsx` dispatch |

---

## Model
### `backend/app/schemas/admin.py` (NEW)
AdminStatsOut / UserAdminOut / CompanyAdminOut / UserStatusUpdate.
![Model — admin schemas](screenshots/13-mvc-model-admin-schemas-code.png)

### `frontend/src/services/adminApi.js` (NEW)
getAdminStats / listUsers / setUserStatus / listAdminJobs / listAdminCompanies.
![Model — adminApi](screenshots/17-mvc-model-adminapi-code.png)

---

## View
### `frontend/src/pages/AdminDashboard.jsx` (NEW)
Stat cards + recent users + platform health.
![View — admin dashboard](screenshots/18-mvc-view-admin-dashboard-code.png)
![Stitch — admin dashboard](screenshots/09-stitch-admin-dashboard-desktop.png)

### `frontend/src/pages/AdminUsers.jsx` (NEW)
User table + role filter + enable/disable.
![View — admin users](screenshots/19-mvc-view-admin-users-code.png)
![Stitch — admin users](screenshots/11-stitch-admin-users-desktop.png)

### `components/dashboard/adminChrome.js` (NEW — frontend Controller/nav)
![Controller — admin chrome](screenshots/20-mvc-controller-admin-chrome-code.png)

(`AdminJobs.jsx` + `AdminCompanies.jsx` are sibling list views.)

---

## Controller
### `backend/app/services/admin_service.py` (NEW)
stats / list_users / set_user_status (cannot disable self) / list_jobs / list_companies.
![Controller — admin service](screenshots/14-mvc-controller-admin-service-code.png)

### `backend/app/routers/admin.py` (NEW)
`/admin/*` under `require_role("admin")`.
![Controller — admin router](screenshots/15-mvc-controller-admin-router-code.png)

### `backend/seed_admin.py` (NEW — tool)
Idempotent admin creation (self-registration is blocked).
![Tool — seed admin](screenshots/16-admin-seed-script-code.png)

---

## Flow
![Admin Panel flow](screenshots/08-admin-flow.png)
