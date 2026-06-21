# Sprint 14 — Report (Notifications)

> **Outcome:** Users get in-app notifications (live bell + feed), auto-created on
> key events. **11/11 API tests pass; build clean.**

## 1. What shipped
| Capability | How |
|------------|-----|
| Notifications feed | `GET /notifications` → role-aware NotificationsPage |
| Unread badge | `GET /notifications/unread-count` → live NotificationBell |
| Mark read / all | `PUT /notifications/{id}/read`, `PUT /notifications/read-all` |
| Auto-notify | hooks on apply / status change / interview / public apply |

## 2. Database
`notifications` table, migration `6e3bd8c7df68`.
![notifications table](screenshots/01-notifications-table.png)

## 3. Backend & frontend
Backend: `models/notification.py`, `schemas/notification.py`,
`services/notification_service.py` (notify + queries), `routers/notification.py`;
`notify()` hooks in application/interview/public services. Frontend:
`NotificationBell.jsx` (in `DashboardLayout`), `NotificationsPage.jsx`,
`notificationApi.js`.
![Notifications API](screenshots/02-notifications-api.png)
![Stitch — notifications](screenshots/09-stitch-notifications-desktop.png)

## 4. Testing
`backend/check_notifications_api.py` — **11/11 passed**: auth 401, empty list,
apply → recruiter notification (type=application) + unread-count, status change →
candidate notification, interview → candidate notification, mark-read ownership
403, owner mark-read, mark-all → unread 0. `npm run build` clean.

## 5. MVC flow
![MVC flow](screenshots/08-notifications-mvc-flow.png)

## 6. Problems & fixes
- **Don't break the primary action.** `notify()` wraps insert in try/except +
  rollback and is called after the parent commit, so a notification failure never
  fails an application/interview.
- **Stale-bell removal.** Replaced the two static bells in `DashboardLayout`
  (desktop + mobile) with the live `NotificationBell`; removed the now-unused
  `IconBell` import and a leftover duplicate-attribute `<div>`.

## 7. Verification checklist
- [x] `notifications` table + migration
- [x] list / unread-count / read / read-all (owner-scoped)
- [x] auto-notify hooks (apply / status / interview / public)
- [x] live bell + feed in the shared shell
- [x] 11/11 API tests; frontend build clean
- [x] docs + Stitch + MVC + screenshots + PDF

## 8. Notes / deferred
- Real-time push (WebSocket/SSE) and email notifications are future work; the bell
  refreshes on page load today.
