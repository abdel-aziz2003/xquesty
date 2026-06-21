# MVC Chapter — Sprint 13: Interview Management

## Overview
| Layer | Files |
|-------|-------|
| **Model** | `models/interview.py`, `schemas/interview.py`, migration `ed6b422bec7e` — frontend `services/interviewApi.js` |
| **View** | `pages/InterviewList.jsx`, `pages/ScheduleInterview.jsx`, `components/interview/InterviewCard.jsx` |
| **Controller** | `routers/interview.py`, `services/interview_service.py`, `main.py` — frontend `App.jsx` routes, schedule/manage handlers |

---

## Model
### `backend/app/models/interview.py` (NEW)
ORM for `interviews` (application FK + scheduled_at/mode/status/notes; application relationship).
![Model — interview model](screenshots/13-mvc-model-interview-model-code.png)

### `backend/app/schemas/interview.py` (NEW)
Create/Update/Out + mode/status validators + display fields (candidate_label, job_title).
![Model — interview schemas](screenshots/14-mvc-model-interview-schemas-code.png)

### migration `ed6b422bec7e` (NEW)
![Model — migration](screenshots/15-mvc-model-interview-migration-code.png)

### `frontend/src/services/interviewApi.js` (NEW)
schedule / listMine / listForApplication / update.
![Model — interviewApi](screenshots/18-mvc-model-interviewapi-code.png)

---

## View
### `frontend/src/pages/InterviewList.jsx` (NEW)
Role-aware list; recruiters manage (reschedule / complete).
![View — interview list](screenshots/19-mvc-view-interview-list-code.png)
![Stitch — interviews list](screenshots/09-stitch-interviews-list-desktop.png)

### `frontend/src/pages/ScheduleInterview.jsx` (NEW)
Recruiter schedule form.
![View — schedule interview](screenshots/20-mvc-view-schedule-interview-code.png)
![Stitch — schedule form](screenshots/11-stitch-interview-schedule-desktop.png)

---

## Controller
### `backend/app/services/interview_service.py` (NEW)
create/list/per-application/update with ownership (recruiter owns the
application's job; candidate owns the application).
![Controller — interview service](screenshots/16-mvc-controller-interview-service-code.png)

### `backend/app/routers/interview.py` (NEW)
schedule / me / per-application / update with role guards.
![Controller — interview router](screenshots/17-mvc-controller-interview-router-code.png)

---

## MVC Flow
![MVC flow — Interviews](screenshots/08-interviews-mvc-flow.png)
