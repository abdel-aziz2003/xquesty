# Sprint 6 — Report (Job Offers)

> **Outcome:** Recruiters can **create, list, view, edit, publish and delete** job
> offers tied to their company. **21/21 API tests pass; frontend builds clean.**
> Jobs are the entity candidates apply to (Sprint 7) and are matched against
> (Sprint 9).

## 1. What shipped
| Capability | How |
|------------|-----|
| Create job | form → `POST /jobs` (201; company_id auto from recruiter's company) |
| List jobs | `GET /jobs` → list page with status filters |
| View job | `GET /jobs/{id}` → details page |
| Edit / publish | `PUT /jobs/{id}` (Publish sets status=open) |
| Delete | `DELETE /jobs/{id}` (204) |

## 2. Database
`job_offers` (FK → company_profiles + users), migration `5fabeed41876` applied.
`required_skills` stored as JSON list; `status` default `draft`.
![job_offers table](screenshots/01-jobs-table.png)

## 3. Backend files
| File | Role |
|------|------|
| `models/job.py` | Model — JobOffer ORM |
| `schemas/job.py` | Model — Create/Update/Out + validators |
| `services/job_service.py` | Controller — rules (company-exists 400, ownership 403/404) |
| `routers/job.py` | Controller — /jobs CRUD + GET /{id} |
| `main.py`, `models/__init__.py`, `models/company.py` | edited |

![Job Offers API](screenshots/02-jobs-api.png)

## 4. Frontend files
`pages/JobOffers.jsx`, `JobOfferForm.jsx`, `JobOfferDetails.jsx`;
`services/jobApi.js`; `utils/jobFormat.js`; `components/dashboard/recruiterChrome.js`.
Routes added in `App.jsx`; recruiter dashboard Job Postings/Post/Create repointed.
![Stitch — list](screenshots/09-stitch-jobs-list-desktop.png)
![Stitch — mobile](screenshots/10-stitch-jobs-list-mobile.png)

## 5. Validation
title required (1–200); employment_type/experience_level/status allow-lists;
salary_min/max ≥ 0 and max ≥ min; required_skills a list. Server returns 422;
client mirrors. (See SPRINT_ARCHITECTURE §5.)

## 6. Testing
`backend/check_jobs_api.py` — **21/21 passed**: auth (401/403), no-company (400),
validation (422 ×2), create (201) + skills round-trip, list, get-by-id (candidate
can read), partial update, ownership (other recruiter 403), unknown id (404),
delete (204→404). `npm run build` clean.

## 7. MVC flow
![MVC flow](screenshots/08-jobs-mvc-flow.png)

## 8. Problems & fixes
- **Job needs a company.** A recruiter could try to post before creating a
  company. *Fix:* `create_job` returns 400 "Create a company profile before
  posting a job."; the UI surfaces the message.
- **Skills shape.** UI uses a comma-separated field; parsed to a JSON list before
  POST and joined back for editing.

## 9. Verification checklist
- [x] `job_offers` table + migration applied (FKs + indexes)
- [x] `/jobs` CRUD + `GET /jobs/{id}` with role/ownership guards
- [x] Validation 422 server-side, mirrored client-side
- [x] List/detail/create/edit pages in the recruiter portal; dashboard links repointed
- [x] 21/21 API tests; frontend build clean
- [x] Docs + Stitch chapter + MVC mapping + screenshots + PDF

## 10. Notes / deferred
- "View Applicants" count + applicants summary are placeholders until Sprint 7.
- `GET /jobs` currently returns the recruiter's own jobs; a public/candidate
  browse list comes with Sprint 10 (public links) / candidate flows.

## Upgrade — Job Offers (report)

Delivered auto public link on create, disable/enable/archive, enriched
`JobOfferOut` (is_active/archived_at/public_slug/applicants_count), and the
recruiter list/detail management UI. Backend covered by `check_upgrade_api.py`
(59/59) plus the original `check_jobs_api.py` (21/21). Frontend `npm run build`
clean, `npm run lint` clean.

<!-- UPGRADE-RDJA -->
## Migration & environment note (upgrade)

- **Migration `b2d4f6a8c1e3`** — *this* upgrade: `recruiter_profiles.profile_picture_url`
  + `gender`; `job_offers.is_active` (server_default true) + `archived_at`;
  `job_offer_links.regenerated_at`; `archived` added to the job status set.
- **Migration `57d9ab212763`** — added by **concurrent Sprint 17 (admin control
  center)** work, chained *after* `b2d4f6a8c1e3`. The chain is clean and linear
  (`a1c2e3f4d5b6 -> b2d4f6a8c1e3 -> 57d9ab212763`, single head).
- A **stale uvicorn on port 8125** runs an older code snapshot — **ignore it**.
  Always test against a **fresh** server started from the current code (we used 8127).
