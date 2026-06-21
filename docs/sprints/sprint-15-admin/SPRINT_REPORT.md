# Sprint 15 — Report (Admin Panel)

> **Outcome:** An admin-only panel for platform stats, user management
> (enable/disable), and platform-wide jobs/companies. **17/17 API tests pass;
> build clean.** No schema change.

## 1. What shipped
| Capability | How |
|------------|-----|
| Platform stats | `GET /admin/stats` → admin dashboard cards + health |
| User management | `GET /admin/users[?role=]` + `PUT /admin/users/{id}/status` |
| Oversight | `GET /admin/jobs`, `GET /admin/companies` |
| Admin access | role dispatcher routes admins → AdminDashboard; seeded admin |

## 2. Backend
`schemas/admin.py`, `services/admin_service.py`, `routers/admin.py` (admin-guarded),
`seed_admin.py`. No migration — aggregates existing tables.
![Admin API](screenshots/02-admin-api.png)

## 3. Frontend
`AdminDashboard.jsx`, `AdminUsers.jsx`, `AdminJobs.jsx`, `AdminCompanies.jsx`,
`adminChrome.js`, `adminApi.js`; `Dashboard.jsx` dispatches admins.
![Stitch — admin dashboard](screenshots/09-stitch-admin-dashboard-desktop.png)
![Stitch — admin users](screenshots/11-stitch-admin-users-desktop.png)

## 4. Testing
`backend/check_admin_api.py` — **17/17 passed**: admin self-register blocked (422),
auth (401, recruiter/candidate 403), stats (keys + counts), users + role filter,
enable/disable + **cannot disable self (400)**, jobs + companies lists. Requires
`seed_admin.py` first. `npm run build` clean.

## 5. Flow
![Admin Panel flow](screenshots/08-admin-flow.png)

## 6. Problems & fixes
- **Admin can't self-register.** By design (Sprint 2 schema). Added an idempotent
  `seed_admin.py` so an admin exists for the panel and tests.
- **No self-lockout.** `set_user_status` refuses to disable the calling admin (400).

## 7. Verification checklist
- [x] admin-guarded stats/users/status/jobs/companies endpoints
- [x] seeding script; self-registration blocked
- [x] admin dashboard + users/jobs/companies pages; dispatcher routes admins
- [x] 17/17 API tests; frontend build clean
- [x] docs + Stitch + MVC + screenshots + PDF

## 8. Notes / deferred
- Bulk actions, audit logs, and admin-editable platform settings are future work.
