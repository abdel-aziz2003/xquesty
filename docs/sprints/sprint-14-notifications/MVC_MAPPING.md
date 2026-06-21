# MVC Chapter — Sprint 14: Notifications

## Overview
| Layer | Files |
|-------|-------|
| **Model** | `models/notification.py`, `schemas/notification.py`, migration `6e3bd8c7df68` — frontend `services/notificationApi.js` |
| **View** | `pages/NotificationsPage.jsx`, `components/dashboard/NotificationBell.jsx` |
| **Controller** | `routers/notification.py`, `services/notification_service.py` (+ notify hooks in application/interview/public services), `main.py` — frontend `App.jsx` route |

---

## Model
### `backend/app/models/notification.py` (NEW)
ORM for `notifications` (user_id FK, title, message, type, is_read).
![Model — notification model](screenshots/13-mvc-model-notification-model-code.png)

### `backend/app/schemas/notification.py` (NEW)
![Model — notification schemas](screenshots/14-mvc-model-notification-schemas-code.png)

### migration `6e3bd8c7df68` (NEW)
![Model — migration](screenshots/15-mvc-model-notification-migration-code.png)

### `frontend/src/services/notificationApi.js` (NEW)
list / unreadCount / markRead / markAllRead.
![Model — notificationApi](screenshots/18-mvc-model-notificationapi-code.png)

---

## View
### `frontend/src/components/dashboard/NotificationBell.jsx` (NEW)
Top-bar bell with a live unread badge.
![View — notification bell](screenshots/19-mvc-view-notification-bell-code.png)

### `frontend/src/pages/NotificationsPage.jsx` (NEW)
Role-aware feed; click row → read; mark-all.
![View — notifications page](screenshots/20-mvc-view-notifications-page-code.png)
![Stitch — notifications](screenshots/09-stitch-notifications-desktop.png)

---

## Controller
### `backend/app/services/notification_service.py` (NEW)
`notify()` (best-effort) + list/unread/mark-read/mark-all. Hooks added to
application apply/update_status, interview create, public apply.
![Controller — notification service](screenshots/16-mvc-controller-notification-service-code.png)

### `backend/app/routers/notification.py` (NEW)
![Controller — notification router](screenshots/17-mvc-controller-notification-router-code.png)

---

## MVC Flow
![MVC flow — Notifications](screenshots/08-notifications-mvc-flow.png)
