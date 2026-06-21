# MVC Chapter — Sprint 10: Public Job Links

## Overview
| Layer | Files |
|-------|-------|
| **Model** | `models/job_link.py`, `schemas/public.py`, migration `372e84fba0bf` (+ `models/application.py` extended) — frontend `services/publicApi.js` |
| **View** | `pages/PublicJob.jsx`, `components/public/PublicApplicationForm.jsx` |
| **Controller** | `routers/public.py` (link_router + public_router), `services/public_service.py`, `main.py` — frontend `App.jsx` public route, Share handler |

---

## Model
### `backend/app/models/job_link.py` (NEW)
ORM for `job_offer_links` (unique job_offer_id + unique slug + is_active).
![Model — job link model](screenshots/13-mvc-model-joblink-model-code.png)

### `backend/app/schemas/public.py` (NEW)
JobLinkOut, **PublicJobOut** (sanitized — no recruiter internals),
PublicApplicationCreate (regex email validator).
![Model — public schemas](screenshots/14-mvc-model-public-schemas-code.png)

### migration `372e84fba0bf` (NEW)
job_offer_links + applications (candidate_id nullable, applicant_name/email,
source with server_default).
![Model — migration](screenshots/15-mvc-model-links-migration-code.png)

### `frontend/src/services/publicApi.js` (NEW)
createPublicLink / getPublicJob / publicApply.
![Model — publicApi](screenshots/17-mvc-model-publicapi-code.png)

---

## View
### `frontend/src/pages/PublicJob.jsx` (NEW)
Public, chrome-free job page (outside RequireAuth).
![View — public job](screenshots/18-mvc-view-publicjob-code.png)
![Stitch — public job](screenshots/09-stitch-public-job-desktop.png)

### `components/public/PublicApplicationForm.jsx` (NEW)
Anonymous apply form with success state.
![View — public form](screenshots/20-mvc-view-public-form-code.png)

---

## Controller
### `backend/app/services/public_service.py` (NEW)
create_or_get_link (ownership), get_public_job (sanitized, active only),
public_apply (Application source=public).
![Controller — public service](screenshots/16-mvc-controller-public-service-code.png)

### `backend/app/routers/public.py` (NEW)
`link_router` (recruiter) + `public_router` (no auth).
![Controller — public router](screenshots/19-mvc-controller-public-router-code.png)

---

## MVC Flow
![MVC flow — Public Links](screenshots/08-public-mvc-flow.png)

## Upgrade — MVC additions (Public Links)

| Layer | Files |
|-------|-------|
| **Model** | `models/job_link.py` (`regenerated_at`), `schemas/public.py`; frontend `services/publicApi.js` (`regeneratePublicLink`) |
| **View** | `pages/PublicJob.jsx`, `components/public/PublicApplicationFlow.jsx`, `components/recruiter/JobPublicLinkCard.jsx` |
| **Controller** | `services/public_service.py` (`regenerate_link`, availability, dup guard), `routers/public.py`; frontend Login/Register return-URL logic |
