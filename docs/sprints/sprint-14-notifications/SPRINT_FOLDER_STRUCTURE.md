# Sprint 14 — Folder Structure (Notifications)

## Backend
```
backend/app/
├── main.py                          EDIT  include notifications router
├── models/__init__.py               EDIT  import Notification
├── models/notification.py           NEW   Notification ORM
├── schemas/notification.py          NEW   NotificationOut
├── services/notification_service.py NEW   notify() + list/unread/mark-read/mark-all
├── services/application_service.py   EDIT  notify on apply + status change
├── services/interview_service.py     EDIT  notify on interview scheduled
├── services/public_service.py        EDIT  notify on public application
└── routers/notification.py          NEW   /notifications endpoints
alembic/versions/6e3bd8c7df68_create_notifications_table.py   NEW
backend/check_notifications_api.py   NEW   end-to-end test (stdlib)
```

## Frontend
```
frontend/src/
├── App.jsx                          EDIT  route /notifications
├── pages/NotificationsPage.jsx      NEW   role-aware feed
├── components/dashboard/NotificationBell.jsx   NEW  live bell (unread badge)
├── components/dashboard/DashboardLayout.jsx    EDIT  use NotificationBell in top bars
└── services/notificationApi.js      NEW   notifications API client
```

## MVC at a glance
| Layer | Backend | Frontend |
|-------|---------|----------|
| Model | `models/notification.py`, `schemas/notification.py`, migration | `services/notificationApi.js` |
| View | — | `NotificationsPage.jsx`, `NotificationBell.jsx` |
| Controller | `routers/notification.py`, `services/notification_service.py` (+ notify hooks), `main.py` | `App.jsx` route, bell/feed handlers |
