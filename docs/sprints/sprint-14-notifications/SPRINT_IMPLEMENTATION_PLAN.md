# Sprint 14 — Implementation Plan (Notifications)

## Phase A — Database
1. `models/notification.py` — Notification (user_id FK, title, message, type, is_read).
2. Register in `models/__init__.py`; migration `6e3bd8c7df68` → upgrade head.

## Phase B — Backend MVC
3. `services/notification_service.py` — `notify()` (best-effort), list_for_user,
   unread_count, mark_read (owner), mark_all_read.
4. `routers/notification.py` — list / unread-count / read / read-all; mount in main.
5. Hooks: call `notify()` from application apply + update_status, interview
   create, public apply (after the parent commit).

## Phase C — Frontend MVC
6. `services/notificationApi.js`; `components/dashboard/NotificationBell.jsx`
   (unread badge → /notifications); render it in `DashboardLayout` top bars.
7. `pages/NotificationsPage.jsx` (role-aware feed; click row → read; mark-all);
   route `/notifications`.

## Phase D — Testing
8. `backend/check_notifications_api.py` — **11/11 passed** (auth 401, empty,
   auto-notify on apply→recruiter + unread-count, status→candidate,
   interview→candidate, mark-read ownership 403, mark-all→unread 0). Build clean.

## Phase E — Docs, screenshots, PDF
9. Stitch notifications desktop/mobile; `capture_code_screenshots.py`,
   `capture_db_tables.py`, `build_pdf.py 14`.

## Screenshots
01 table · 02 API · 08 flow · 09–10 Stitch · 13–20 MVC code.
