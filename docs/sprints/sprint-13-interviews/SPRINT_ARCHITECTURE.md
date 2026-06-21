# Sprint 13 — Architecture (Interview Management)

> **Goal:** Recruiters schedule/manage interviews on applications; candidates see
> their interviews. Adds the `interviews` table, `/interviews` endpoints, list +
> schedule pages, and makes the candidate dashboard "Interviews" count real.

**Builds on:** Sprint 7 (applications — the thing an interview is attached to),
Sprint 6 (jobs — ownership), Sprint 12 (candidate dashboard).

## 1. Database — `interviews`
| Column | Type | Notes |
|--------|------|-------|
| `id` | UUID | PK |
| `application_id` | UUID | FK→applications.id, CASCADE, indexed |
| `scheduled_at` | DateTime(tz) | NOT NULL |
| `mode` | String(20) | remote / onsite / phone |
| `location_or_link` | String(500) | meeting link or address |
| `status` | String(20) | scheduled (default) / completed / cancelled |
| `notes` | Text | optional |
| `created_at` / `updated_at` | DateTime(tz) | audit |

Migration `ed6b422bec7e`.

![interviews table](screenshots/01-interviews-table.png)

## 2. Backend layered design
```
routers/interview.py -> services/interview_service.py -> models/interview.py
  ownership: an interview belongs to an application; the recruiter who owns the
  application's job may schedule/update; the candidate who owns the application
  (and that recruiter) may read.
shaped by schemas/interview.py (Create/Update/Out + candidate_label/job_title)
```

## 3. API endpoints
![Interviews API](screenshots/02-interviews-api.png)

| Method | Path | Auth | Returns |
|--------|------|------|---------|
| POST | `/interviews` | recruiter (owns app's job) | `201` · `403`/`404` · `422` |
| GET | `/interviews/me` | any authed | role-aware list |
| GET | `/interviews/application/{id}` | owner candidate / owning recruiter | `200` · `403`/`404` |
| PUT | `/interviews/{id}` | recruiter (owner) | `200` · `403`/`404` · `422` |

`InterviewOut` carries `candidate_label` (the applicant) + `job_title` for display.

## 4. Frontend
```
/interviews                              InterviewList   (role-aware; recruiter can manage)
/applications/:appId/schedule-interview  ScheduleInterview (recruiter form)
components/interview/InterviewCard.jsx   date/time + mode + status + actions
services/interviewApi.js                 schedule/listMine/listForApplication/update
```
The recruiter applicants page gains a **Schedule** button per applicant; the
recruiter sidebar **Pipeline** item routes to `/interviews`.

## 5. Cross-module effect
`dashboard_service.candidate_stats` now counts **scheduled** interviews on the
candidate's applications → the candidate dashboard "Interviews" tile is live.

## 6. Validation & security
`mode` ∈ {remote,onsite,phone}; `status` ∈ {scheduled,completed,cancelled} (422).
Scheduling/updating requires the **recruiter** role + ownership of the
application's job; reads require candidate-owns-application or recruiter-owns-job.

## 7. Exit criteria
- [x] `interviews` table + migration
- [x] schedule/list/per-application/update endpoints with role + ownership guards
- [x] interview list (role-aware) + schedule form; applicants "Schedule" button
- [x] candidate dashboard "Interviews" now live
- [x] 19/19 API tests; frontend builds clean
- [x] docs + Stitch + MVC + screenshots + PDF
