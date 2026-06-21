# MVC Chapter — Sprint 6: Job Offers

## Overview
| Layer | Files |
|-------|-------|
| **Model** | `models/job.py`, `schemas/job.py`, migration `5fabeed41876` — frontend `services/jobApi.js` |
| **View** | `pages/JobOffers.jsx`, `pages/JobOfferForm.jsx`, `pages/JobOfferDetails.jsx` (+ shared `components/dashboard/` shell) |
| **Controller** | `routers/job.py`, `services/job_service.py`, `core/deps.py` (reused), `main.py` — frontend `recruiterChrome.js` nav, form submit handlers, `App.jsx` routes |

---

## Model

### `backend/app/models/job.py` (NEW)
**Why Model:** SQLAlchemy ORM mapping the `job_offers` table. A job belongs to a
company (FK) and a recruiter (FK); `required_skills` is a JSON list.
```python
class JobOffer(Base):
    __tablename__ = "job_offers"
    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=uuid.uuid4)
    company_id = mapped_column(Uuid, ForeignKey("company_profiles.id", ondelete="CASCADE"), index=True)
    recruiter_id = mapped_column(Integer, ForeignKey("users.id", ondelete="CASCADE"), index=True)
    title = mapped_column(String(200), nullable=False)
    required_skills = mapped_column(JSON)
    status = mapped_column(String(20), default="draft")
    company = relationship("CompanyProfile", back_populates="jobs")
```
![Model — job model](screenshots/13-mvc-model-job-model-code.png)

### `backend/app/schemas/job.py` (NEW)
**Why Model:** Pydantic Create/Update/Out + allow-list validators (employment_type,
experience_level, status) and `salary >= 0`.
![Model — job schemas](screenshots/14-mvc-model-job-schemas-code.png)

### migration `5fabeed41876_create_job_offers_table.py` (NEW)
`op.create_table("job_offers", ...)` with FKs + indexes on company_id/recruiter_id.
![Model — migration](screenshots/15-mvc-model-job-migration-code.png)

### `frontend/src/services/jobApi.js` (NEW)
**Why Model:** API client (reuses authApi axios): listMyJobs/getJob/createJob/
updateJob/deleteJob.
![Model — jobApi](screenshots/16-mvc-model-jobapi-code.png)

---

## View

### `frontend/src/pages/JobOffers.jsx` (NEW)
**Why View:** the Job Postings list; renders job cards + client-side status filter
inside the recruiter shell.
![View — job list](screenshots/17-mvc-view-joblist-code.png)
![Stitch — list desktop](screenshots/09-stitch-jobs-list-desktop.png)

### `frontend/src/pages/JobOfferForm.jsx` (NEW)
**Why View:** controlled create/edit form (selects, salary inputs, skills field);
its submit handler is the inline Controller calling the Model.
![View — job form](screenshots/18-mvc-view-jobform-code.png)
![Stitch — form](screenshots/12-stitch-job-form-desktop.png)

### `frontend/src/pages/JobOfferDetails.jsx` (NEW)
**Why View:** read view (header + description + skills + overview) with Edit/Delete.
![Stitch — details](screenshots/11-stitch-job-details-desktop.png)

---

## Controller

### `backend/app/routers/job.py` (NEW)
**Why Controller:** FastAPI router; applies `require_role("recruiter")` (own
routes) / `get_current_user` (read), delegates to the service.
![Controller — job router](screenshots/19-mvc-controller-job-router-code.png)

### `backend/app/services/job_service.py` (NEW)
**Why Controller:** business rules — "company must exist" (400), ownership
(403/404), persistence.
![Controller — job service](screenshots/20-mvc-controller-job-service-code.png)

### frontend Controller
`App.jsx` (routes `/jobs`, `/jobs/new`, `/jobs/:id`, `/jobs/:id/edit`),
`recruiterChrome.js` (nav config + `makeGo`), and the form submit handlers.

---

## MVC Flow
![MVC flow — Job Offers](screenshots/08-jobs-mvc-flow.png)

The **View** (form) collects job input, a **Controller** (router+service) checks
the recruiter role + company and coordinates, the **Model** (JobOffer) stores it,
and the **View** (details) shows the saved job.

## Upgrade — MVC additions (Job Offers)

| Layer | Files |
|-------|-------|
| **Model** | `schemas/job.py` (`ApplicantOut`, new `JobOfferOut` fields), `models/job.py` (`is_active`, `archived_at`); frontend `services/jobApi.js` (disable/enable/archive/listJobApplicants) |
| **View** | `pages/JobOffers.jsx`, `pages/JobOfferDetails.jsx`, `components/recruiter/JobPublicLinkCard.jsx` |
| **Controller** | `services/job_service.py` (`_attach_meta`, auto-link, disable/enable/archive), `routers/job.py` (new routes) |
