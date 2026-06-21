# Sprint 15 — Admin Panel (index)

An admin-only panel: platform stats, user management (enable/disable), and
platform-wide jobs/companies listings. Admins are **seeded manually**
(self-registration is blocked); the role dispatcher routes admins to the admin
dashboard.

## Documents
- `SPRINT_ARCHITECTURE.md` · `SPRINT_FOLDER_STRUCTURE.md` · `SPRINT_IMPLEMENTATION_PLAN.md`
- `STITCH_DESIGN.md` (admin dashboard + users, desktop + mobile) · `MVC_MAPPING.md` · `SPRINT_REPORT.md`
- `sprint-15-admin.pdf`

## Endpoints (role=admin)
- `GET /admin/stats`
- `GET /admin/users[?role=]`
- `PUT /admin/users/{id}/status`
- `GET /admin/jobs`
- `GET /admin/companies`

## Seeding an admin
```
backend\.venv\Scripts\python.exe backend\seed_admin.py            # admin@xquesty.com / Admin!2345
backend\.venv\Scripts\python.exe backend\seed_admin.py you@x.com "YourPass123"
```

## Rebuild
```
backend\.venv\Scripts\python.exe docs\tools\capture_code_screenshots.py
backend\.venv\Scripts\python.exe docs\tools\build_pdf.py 15
```
