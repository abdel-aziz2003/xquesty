# Sprint 14 — Architecture (Notifications)

> **Goal:** Notify users about important actions. Adds the `notifications` table,
> a `/notifications` API, a live top-bar bell, a notifications feed, and
> best-effort auto-notify hooks in existing services.

**Builds on:** Sprints 7 (applications), 13 (interviews), 10 (public apply).

## 1. Database — `notifications`
| Column | Type | Notes |
|--------|------|-------|
| `id` | UUID | PK |
| `user_id` | Integer | FK→users.id, CASCADE, indexed |
| `title` | String(200) | short headline |
| `message` | Text | one-line detail |
| `type` | String(30) | application / interview / status / system |
| `is_read` | Boolean | default false |
| `created_at` | DateTime(tz) | audit |

Migration `6e3bd8c7df68`.

![notifications table](screenshots/01-notifications-table.png)

## 2. The notify() helper + hooks
`notification_service.notify(db, user_id, title, message, type)` inserts a row and
**never raises into the caller** (try/except + rollback) — a notification failure
must not break the primary action. It is called AFTER the parent entity is
committed, from:
- `application_service.apply` → recruiter ("New application")
- `application_service.update_status` → candidate ("Application update")
- `interview_service.create_interview` → candidate ("Interview scheduled")
- `public_service.public_apply` → recruiter ("New application" via public link)

Public applicants have no account (`candidate_id` is None) → `notify()` no-ops.

## 3. API endpoints
![Notifications API](screenshots/02-notifications-api.png)

| Method | Path | Auth | Returns |
|--------|------|------|---------|
| GET | `/notifications` | any authed | newest-first list |
| GET | `/notifications/unread-count` | any authed | `{unread:N}` |
| PUT | `/notifications/{id}/read` | any authed (owner) | the updated row · `403`/`404` |
| PUT | `/notifications/read-all` | any authed | `{updated:N}` |

## 4. Frontend
```
components/dashboard/NotificationBell.jsx  top-bar bell: unread badge -> /notifications
pages/NotificationsPage.jsx                role-aware feed; click row -> read; mark-all
services/notificationApi.js                list / unreadCount / markRead / markAllRead
```
`DashboardLayout` now renders `NotificationBell` (desktop + mobile bars), so the
badge appears across every authenticated page.

## 5. Security
All endpoints require a valid token. `mark_read` is owner-only (403 otherwise).
Notifications are always scoped to `current_user.id`.

## 6. Exit criteria
- [x] `notifications` table + migration
- [x] list / unread-count / read / read-all endpoints (owner-scoped)
- [x] best-effort auto-notify hooks on application/status/interview/public events
- [x] live bell (badge) + notifications feed wired into the shared shell
- [x] 11/11 API tests; frontend builds clean
- [x] docs + Stitch + MVC + screenshots + PDF
