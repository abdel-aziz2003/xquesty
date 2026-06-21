# Sprint 14 — Notifications (index)

In-app notifications: a live bell with an unread badge + a notifications feed.
Notifications are **auto-created** on key events (new application, status change,
interview scheduled, public application).

## Documents
- `SPRINT_ARCHITECTURE.md` · `SPRINT_FOLDER_STRUCTURE.md` · `SPRINT_IMPLEMENTATION_PLAN.md`
- `STITCH_DESIGN.md` (notifications desktop + mobile) · `MVC_MAPPING.md` · `SPRINT_REPORT.md`
- `sprint-14-notifications.pdf`

## Fields (`notifications`)
`id` (UUID), `user_id` (FK→users), `title`, `message`, `type`
(application/interview/status/system), `is_read`, `created_at`.

## Endpoints
- `GET /notifications` · `GET /notifications/unread-count`
- `PUT /notifications/{id}/read` · `PUT /notifications/read-all`

## Auto-notify hooks
`notification_service.notify()` (best-effort, never raises) is called from:
new application → recruiter; status change → candidate; interview scheduled →
candidate; public application → recruiter.

## Rebuild
```
backend\.venv\Scripts\python.exe docs\tools\capture_code_screenshots.py
backend\.venv\Scripts\python.exe docs\tools\capture_db_tables.py
backend\.venv\Scripts\python.exe docs\tools\build_pdf.py 14
```
