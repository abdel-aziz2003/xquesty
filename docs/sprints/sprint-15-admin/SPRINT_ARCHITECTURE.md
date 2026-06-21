# Sprint 15 — Architecture (Admin Panel)

> **Goal:** Give admins a panel to manage users, see platform stats, and review
> all jobs/companies. No new table — aggregates/queries existing data behind an
> **admin role guard**.

**Builds on:** Sprint 2 (roles + `require_role`), and every entity table built
since (users, companies, jobs, applications, interviews).

## 1. No schema change; admin role
This sprint adds **no migration**. The `admin` role already exists (Sprint 2,
`UserRole.ADMIN`) and self-registration is blocked in `UserCreate` — admins are
seeded with `backend/seed_admin.py` (idempotent: create/reset an admin).

## 2. Backend layered design
```
routers/admin.py (require_role "admin")
  -> services/admin_service.py
       stats()            counts across User/CompanyProfile/JobOffer/Application/Interview
       list_users(role)   + set_user_status() (cannot disable self)
       list_jobs() / list_companies()
  shaped by schemas/admin.py (AdminStatsOut, UserAdminOut, CompanyAdminOut) + JobOfferOut
```

## 3. API endpoints
![Admin API](screenshots/02-admin-api.png)

| Method | Path | Returns |
|--------|------|---------|
| GET | `/admin/stats` | counts (users by role, companies, jobs, open_jobs, applications, interviews) |
| GET | `/admin/users[?role=]` | user list |
| PUT | `/admin/users/{id}/status` | toggled user · `400` if disabling self · `404` |
| GET | `/admin/jobs` | all jobs |
| GET | `/admin/companies` | all companies |

All require the **admin** role (401 without token, 403 for non-admins).

## 4. Frontend
```
/dashboard (admin)   AdminDashboard   (dispatched by role)
/admin/users         AdminUsers       (table + role filter + enable/disable)
/admin/jobs          AdminJobs        (all jobs)
/admin/companies     AdminCompanies   (all companies)
components/dashboard/adminChrome.js   admin sidebar/nav config
services/adminApi.js                  stats/users/status/jobs/companies
```
`Dashboard.jsx` (the role dispatcher) now renders `AdminDashboard` for admins.

## 5. Security
Admin self-registration is rejected at the schema (`UserCreate.reject_admin`).
All `/admin/*` endpoints are guarded by `require_role("admin")`. An admin cannot
disable their own account (400).

## 6. Exit criteria
- [x] admin stats / users / status / jobs / companies endpoints (admin-only)
- [x] admin seeding script; self-registration blocked
- [x] admin dashboard + users/jobs/companies pages; dispatcher routes admins
- [x] 17/17 API tests; frontend builds clean
- [x] docs + Stitch + MVC + screenshots + PDF
