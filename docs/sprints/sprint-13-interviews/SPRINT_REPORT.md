# Sprint 13 — Report (Interview Management)

> **Outcome:** Recruiters schedule and manage interviews on applications;
> candidates view their own. The candidate dashboard "Interviews" tile is now
> live. **19/19 API tests pass; build clean.**

## 1. What shipped
| Capability | How |
|------------|-----|
| Schedule | `POST /interviews` (recruiter, owns the application's job) |
| My interviews | `GET /interviews/me` (role-aware) |
| Per application | `GET /interviews/application/{id}` (owner candidate / owning recruiter) |
| Manage | `PUT /interviews/{id}` (reschedule / mark complete / notes) |

## 2. Database
`interviews` (FK→applications), migration `ed6b422bec7e`.
![interviews table](screenshots/01-interviews-table.png)

## 3. Backend & frontend
Backend: `models/interview.py`, `schemas/interview.py`, `services/interview_service.py`,
`routers/interview.py`; `dashboard_service` now counts scheduled interviews.
Frontend: `InterviewList.jsx` (role-aware), `ScheduleInterview.jsx`,
`InterviewCard.jsx`, `interviewApi.js`; "Schedule" on the applicants page.
![Interviews API](screenshots/02-interviews-api.png)
![Stitch — interviews list](screenshots/09-stitch-interviews-list-desktop.png)

## 4. Testing
`backend/check_interviews_api.py` — **19/19 passed**: auth (401, candidate 403,
other-recruiter 403), bad mode 422, schedule 201 + candidate_label/job_title,
candidate + recruiter `/me`, per-application, update→completed + ownership 403,
**candidate dashboard interviews count live**. `npm run build` clean.

## 5. MVC flow
![MVC flow](screenshots/08-interviews-mvc-flow.png)

## 6. Problems & fixes
- **Role-aware list.** `GET /interviews/me` serves both roles: candidates see
  interviews on their applications; recruiters see interviews across their jobs
  (join applications→jobs).
- **Duplicate JSX attribute.** A `<div class= className=>` typo in the schedule
  form was corrected to a single `className`.

## 7. Verification checklist
- [x] `interviews` table + migration
- [x] schedule/list/per-application/update with role + ownership guards
- [x] role-aware list + schedule form; applicants "Schedule" button
- [x] candidate dashboard "Interviews" now live
- [x] 19/19 API tests; frontend build clean
- [x] docs + Stitch + MVC + screenshots + PDF

## 8. Notes / deferred
- Calendar/ICS export and interviewer assignment are future enhancements.
