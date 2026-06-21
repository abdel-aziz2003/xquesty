# Sprint 10 — Report (Public Job Links)

> **Outcome:** Recruiters share a public job link; anyone can view it and apply
> without an account, and those applications appear in the recruiter's applicant
> list. **20/20 public tests + 20/20 applications regression pass; build clean.**

## 1. What shipped
| Capability | How |
|------------|-----|
| Share link | `POST /jobs/{id}/public-link` (idempotent) → slug + path |
| Public view | `GET /public/jobs/{slug}` (no auth, sanitized) |
| Public apply | `POST /public/jobs/{slug}/apply` (no auth, anonymous) |
| Unified inbox | public applications show in `/applications/job/{id}` (source="public") |

## 2. Database
New `job_offer_links` (unique job_offer_id + slug). `applications` extended
(candidate_id nullable + applicant_name/email/source) — **additive & safe**
(`source` added with a server default). Migration `372e84fba0bf`.
![job_offer_links table](screenshots/01-links-table.png)

## 3. Backend & frontend
Backend: `models/job_link.py`, `schemas/public.py`, `services/public_service.py`,
`routers/public.py` (link + public). Frontend: `PublicJob.jsx` (public route),
`PublicApplicationForm.jsx`, `publicApi.js`; Share button on job details.
![Public Links API](screenshots/02-public-api.png)
![Stitch — public job](screenshots/09-stitch-public-job-desktop.png)

## 4. Testing
`backend/check_public_api.py` — **20/20 passed**: link create (200) + idempotent +
candidate 403; public GET no-auth + title/company exposed + **no recruiter_id
leak** + unknown slug 404; public apply 201 + bad email 422; public application
visible to recruiter with `candidate_email`; **platform candidate apply still
works**. Re-ran `check_applications_api.py` → **20/20** (no regression).
`npm run build` clean.

## 5. MVC flow
![MVC flow](screenshots/08-public-mvc-flow.png)

## 6. Problems & fixes
- **NOT NULL column on a populated table.** Autogen added `source` NOT NULL with no
  default → would fail on existing application rows. *Fix:* hand-edited the
  migration to `server_default='platform'`.
- **No email-validator dep.** Avoided Pydantic `EmailStr` (needs an extra package);
  used a regex `field_validator` instead so the build stays dependency-free.
- **Don't leak internals.** The public view is a hand-built sanitized projection
  (`PublicJobOut`), not the full `JobOfferOut`.

## 7. Verification checklist
- [x] `job_offer_links` + additive applications fields (migration applied)
- [x] recruiter link creation (idempotent, ownership)
- [x] public job view + anonymous apply (no auth, sanitized)
- [x] public applications visible to recruiter; platform flow regression-green
- [x] public page (no chrome) + Share button wired in
- [x] 20/20 public + 20/20 applications tests; build clean
- [x] docs + Stitch + MVC + screenshots + PDF

## 8. Notes / deferred
- Link deactivation/expiry and per-link analytics are future enhancements
  (`is_active` already exists to support deactivation).

## Upgrade — Public Job Links (report)

Links regenerate (old slug dies), anonymous applies are de-duplicated by email,
and disabled/archived jobs are hidden from the public link. The public apply flow
is role-aware (guest -> auth with return URL; candidate -> one-click;
recruiter/admin -> blocked). Verified by `check_upgrade_api.py` + original
`check_public_api.py` (20/20). Frontend build + lint clean.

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
