# Sprint 13 — Folder Structure (Interview Management)

## Backend
```
backend/app/
├── main.py                          EDIT  include interviews router
├── models/__init__.py               EDIT  import Interview
├── models/interview.py              NEW   Interview ORM
├── schemas/interview.py             NEW   Create/Update/Out + validators
├── services/interview_service.py    NEW   schedule/list/per-app/update (ownership)
├── services/dashboard_service.py    EDIT  candidate interviews count = scheduled
└── routers/interview.py             NEW   /interviews endpoints
alembic/versions/ed6b422bec7e_create_interviews_table.py   NEW
backend/check_interviews_api.py      NEW   end-to-end test (stdlib)
```

## Frontend
```
frontend/src/
├── App.jsx                          EDIT  routes /interviews, /applications/:appId/schedule-interview
├── pages/
│   ├── InterviewList.jsx            NEW   role-aware interviews list
│   ├── ScheduleInterview.jsx        NEW   recruiter schedule form
│   └── RecruiterApplications.jsx    EDIT  "Schedule" button per applicant
├── components/interview/InterviewCard.jsx   NEW  interview display card
├── components/dashboard/recruiterChrome.js  EDIT  pipeline -> /interviews
└── services/interviewApi.js         NEW   interview API client
```

## MVC at a glance
| Layer | Backend | Frontend |
|-------|---------|----------|
| Model | `models/interview.py`, `schemas/interview.py`, migration | `services/interviewApi.js` |
| View | — | `InterviewList.jsx`, `ScheduleInterview.jsx`, `InterviewCard.jsx` |
| Controller | `routers/interview.py`, `services/interview_service.py`, `main.py` | `App.jsx` routes, schedule/manage handlers |
