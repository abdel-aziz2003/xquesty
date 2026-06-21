# Sprint 10 — Architecture (Public Job Links)

> **Goal:** Recruiters share a public link to a job; anyone can view it and apply
> without an account. Adds `job_offer_links`, public (unauthenticated) endpoints,
> a public job page, and anonymous applications.

**Builds on:** Sprint 6 (jobs), Sprint 5 (company → company_name on the public
view), Sprint 7 (applications — now extended for anonymous applicants).

## 1. Database
**New `job_offer_links`:** `id` UUID, `job_offer_id` UUID FK→job_offers
(**unique**, one link per job), `slug` String(32) unique-indexed (random
`secrets.token_urlsafe`), `is_active` bool, `created_at`.

**`applications` extended (additive, non-breaking):**
- `candidate_id` → **nullable** (public applicants have no user)
- `+ applicant_name` (String 200), `+ applicant_email` (String 255)
- `+ source` (String 20, server_default `'platform'`, so existing rows stay valid)

Migration `372e84fba0bf`. The `source` add used a server default to avoid
breaking existing rows; the platform flow was regression-tested.

![job_offer_links table](screenshots/01-links-table.png)

## 2. Backend layered design
```
routers/public.py
  link_router  (recruiter) POST /jobs/{id}/public-link
  public_router (NO auth)  GET /public/jobs/{slug}, POST /public/jobs/{slug}/apply
   -> services/public_service.py (create_or_get_link, get_public_job, public_apply)
      reads JobOffer + CompanyProfile, writes JobOfferLink + Application(source=public)
   shaped by schemas/public.py (JobLinkOut, PublicJobOut, PublicApplicationCreate)
```

## 3. API endpoints
![Public Links API](screenshots/02-public-api.png)

| Method | Path | Auth | Returns |
|--------|------|------|---------|
| POST | `/jobs/{id}/public-link` | recruiter (owns job) | `200 {slug, path}` · `403`/`404` |
| GET | `/public/jobs/{slug}` | **public** | `200 PublicJobOut` · `404` |
| POST | `/public/jobs/{slug}/apply` | **public** | `201 {ok}` · `404`/`422` |

`PublicJobOut` is a sanitized projection (title, description, location, type,
level, salary, required_skills, company_name, posted_at) — **no recruiter_id or
internal ids leak**. Public apply records an `Application` with `source="public"`,
`candidate_id=NULL`, and the applicant's name/email; it surfaces in the recruiter
applicants view (`candidate_email` falls back to `applicant_email`).

## 4. Frontend
```
/public/jobs/:slug   PublicJob   (PUBLIC route, outside RequireAuth — no app chrome)
components/public/PublicApplicationForm.jsx   anonymous apply form
services/publicApi.js   createPublicLink / getPublicJob / publicApply
```
The recruiter job-details page gains a **Share link** button → creates/copies the
public URL (`window.location.origin + /public/jobs/<slug>`).

## 5. Security
Link creation is recruiter-only + ownership. Public endpoints are intentionally
unauthenticated but return only sanitized data and only for **active** links and
non-closed jobs. Email is validated; payload length-capped.

## 6. Exit criteria
- [x] `job_offer_links` + additive applications fields (migration applied)
- [x] recruiter link creation (idempotent) with ownership
- [x] public job view + anonymous apply (no auth), sanitized
- [x] public applications visible to the recruiter; platform flow unbroken
- [x] public page + share button wired in
- [x] 20/20 public tests + 20/20 applications regression; build clean
- [x] docs + Stitch + MVC + screenshots + PDF

## Upgrade — Link regenerate & role-aware apply

- **Regenerate.** `PUT /jobs/{id}/public-link/regenerate` (owner-only) issues a
  fresh slug and stamps `job_offer_links.regenerated_at`; the old slug 404s.
- **Auto-link** is now created with the job (Sprint 6 upgrade), so a link always
  exists to share.
- **Availability.** `get_public_job` / `public_apply` now treat a **disabled**
  (`is_active=False`) or **closed/archived** job as unavailable (404).
- **Duplicate guard.** A public (anonymous) apply is rejected with 409 if the same
  `applicant_email` already applied to that job.
- **Role-aware apply flow (frontend).** On the public page: a guest is sent to
  candidate **login/register** with a return URL back to the job; a **candidate**
  applies via `POST /applications` (and sees "Already applied"); a **recruiter** or
  **admin** sees a blocked message. An optional anonymous apply remains available.
