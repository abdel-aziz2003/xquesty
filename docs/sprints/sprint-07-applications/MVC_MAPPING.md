# MVC Chapter — Sprint 7: Applications

## Overview
| Layer | Files |
|-------|-------|
| **Model** | `models/application.py`, `schemas/application.py`, migration `af4003d631e7` — frontend `services/applicationApi.js` |
| **View** | `pages/CandidateApplications.jsx`, `pages/ApplyJob.jsx`, `pages/RecruiterApplications.jsx` (+ shared shell) |
| **Controller** | `routers/application.py`, `services/application_service.py`, `core/deps.py` (reused), `main.py` — frontend `candidateChrome.js`, submit/status handlers, `App.jsx` routes |

---

## Model
### `backend/app/models/application.py` (NEW)
ORM for `applications`; UNIQUE (candidate_id, job_offer_id); read-only `job` and
`candidate` relationships (lazy-joined) for response nesting.
![Model — application model](screenshots/13-mvc-model-application-model-code.png)

### `backend/app/schemas/application.py` (NEW)
Create / StatusUpdate (validated) / Out (nested `JobOfferOut` + `candidate_email`).
![Model — application schemas](screenshots/14-mvc-model-application-schemas-code.png)

### migration `af4003d631e7` (NEW)
![Model — migration](screenshots/15-mvc-model-application-migration-code.png)

### `frontend/src/services/applicationApi.js` (NEW)
apply/listMyApplications/withdraw/listApplicantsForJob/updateApplicationStatus.
![Model — applicationApi](screenshots/16-mvc-model-applicationapi-code.png)

---

## View
### `frontend/src/pages/CandidateApplications.jsx` (NEW)
Candidate "My Applications" list + status filter + withdraw.
![View — candidate apps](screenshots/17-mvc-view-candidate-apps-code.png)
![Stitch — candidate apps](screenshots/09-stitch-candidate-apps-desktop.png)

### `frontend/src/pages/ApplyJob.jsx` (NEW)
Cover-letter apply form (route `/jobs/:id/apply`).

### `frontend/src/pages/RecruiterApplications.jsx` (NEW)
Recruiter applicants view with a per-applicant status `<select>`.
![View — recruiter apps](screenshots/18-mvc-view-recruiter-apps-code.png)
![Stitch — applicants](screenshots/11-stitch-recruiter-applicants-desktop.png)

---

## Controller
### `backend/app/routers/application.py` (NEW)
Candidate + recruiter endpoints with role guards.
![Controller — application router](screenshots/19-mvc-controller-application-router-code.png)

### `backend/app/services/application_service.py` (NEW)
apply (404/409), withdraw + status (ownership 403/404), email attach for responses.
![Controller — application service](screenshots/20-mvc-controller-application-service-code.png)

### frontend Controller
`App.jsx` routes; `candidateChrome.js` nav; the apply submit + status-change handlers.

---

## MVC Flow
![MVC flow — Applications](screenshots/08-applications-mvc-flow.png)

## Upgrade — MVC additions (Applications)

| Layer | Files |
|-------|-------|
| **Model** | `schemas/job.py` (`ApplicantOut`), `schemas/recruiter.py` (`RecruiterCandidateDetailOut`); frontend `services/jobApi.js`, `services/recruiterApi.js` |
| **View** | `components/recruiter/ApplicantsList.jsx`, `components/recruiter/ApplicantMatchCard.jsx`, `pages/RecruiterCandidateDetailsPage.jsx` |
| **Controller** | `services/application_service.py` (`list_applicants_for_job`), `services/recruiter_service.py` (`get_candidate_for_recruiter`), `routers/job.py`, `routers/recruiter.py` |
