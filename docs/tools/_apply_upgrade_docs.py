"""
docs/tools/_apply_upgrade_docs.py
=================================
One-off helper: append the "Recruiter Dashboard / Job Sharing / Applicants
upgrade" sections to the affected sprint docs (6, 7, 10, 11) so the docs + PDFs
reflect the upgrade. Idempotent: each file gets the section only once (guarded by
a marker). Run from project root:

    docs/tools/build venv python docs/tools/_apply_upgrade_docs.py
"""

from pathlib import Path

DOCS = Path(__file__).resolve().parent.parent
SPRINTS = DOCS / "sprints"
MARKER = "<!-- UPGRADE-RDJA -->"  # Recruiter Dashboard / Job Sharing / Applicants

WARNING = f"""{MARKER}
## Migration & environment note (upgrade)

- **Migration `b2d4f6a8c1e3`** — *this* upgrade: `recruiter_profiles.profile_picture_url`
  + `gender`; `job_offers.is_active` (server_default true) + `archived_at`;
  `job_offer_links.regenerated_at`; `archived` added to the job status set.
- **Migration `57d9ab212763`** — added by **concurrent Sprint 17 (admin control
  center)** work, chained *after* `b2d4f6a8c1e3`. The chain is clean and linear
  (`a1c2e3f4d5b6 -> b2d4f6a8c1e3 -> 57d9ab212763`, single head).
- A **stale uvicorn on port 8125** runs an older code snapshot — **ignore it**.
  Always test against a **fresh** server started from the current code (we used 8127).
"""

# Per-sprint upgrade content. Keyed by sprint number -> {doc filename: markdown}.
S = {}

# ---------------------------------------------------------------------------
# Sprint 6 — Job Offers
# ---------------------------------------------------------------------------
S[6] = {
    "folder": "sprint-06-job-offers",
    "SPRINT_ARCHITECTURE.md": """
## Upgrade — Job Offer management & sharing

Job offers gained recruiter-facing management and auto-sharing:

- **Auto public link on create.** `job_service.create_job` now creates the
  `job_offer_links` row immediately, so every new job is shareable at once.
- **Disable / enable / archive.** New columns `job_offers.is_active` and
  `job_offers.archived_at` (+ `archived` status) back three owner-only endpoints:
  `PUT /jobs/{id}/disable`, `PUT /jobs/{id}/enable`, `PUT /jobs/{id}/archive`.
  Disabled/archived jobs are hidden from the public link.
- **Enriched list.** `JobOfferOut` now carries `is_active`, `archived_at`,
  `public_slug` and `applicants_count` (slug + count attached by
  `job_service._attach_meta`; they are not columns on the row).
- **Alias** `GET /jobs/recruiter/me` mirrors `GET /jobs`.

Ownership is always derived from the access token; another recruiter gets 403.
""",
    "SPRINT_FOLDER_STRUCTURE.md": """
## Upgrade — files touched (Job Offers)

```
backend/app/models/job.py            is_active + archived_at
backend/app/schemas/job.py           STATUSES += archived; Out fields; ApplicantOut
backend/app/services/job_service.py  _attach_meta, auto-link, disable/enable/archive
backend/app/routers/job.py           recruiter/me, disable, enable, archive, applications, matching
frontend/src/pages/JobOffers.jsx     management actions (copy link, disable, archive)
frontend/src/pages/JobOfferDetails.jsx  link card + applicants + disable/archive
frontend/src/components/recruiter/JobPublicLinkCard.jsx   (NEW)
frontend/src/services/jobApi.js      disableJob/enableJob/archiveJob/listJobApplicants
```
""",
    "SPRINT_IMPLEMENTATION_PLAN.md": """
## Upgrade — steps completed (Job Offers)

1. Added `is_active`/`archived_at` to the model + migration `b2d4f6a8c1e3`.
2. Auto-create the public link inside `create_job`.
3. Added disable/enable/archive service functions + routes (owner-only).
4. Added `_attach_meta` to surface `public_slug` + `applicants_count` on `JobOfferOut`.
5. Frontend: per-job actions on the list, link card + actions on details.
6. Tests: `backend/check_upgrade_api.py` (auto-link, disable/enable/archive,
   isolation) — green.
""",
    "STITCH_DESIGN.md": """
## Stitch — Job Offer management (upgrade)

Grounded in the approved XQuesty design system (`assets/12818573245432219414`,
violet #6d28d9 / emerald #059669 / Inter). The upgrade reuses that system and the
recruiter dashboard shell; new affordances were designed against it:

- **Job Offers list**: status pills (incl. `archived`), an applicants count chip,
  and a per-card action row (View, Copy link, Edit, Disable/Enable, Archive).
- **Job Details**: a "Public application link" card (copy + regenerate) and an
  inline applicants panel.

Prompt used to frame the layout: *"Recruiter job offers list and job detail with a
shareable public-link card (copy + regenerate), status pills, applicant count, and
per-job manage actions; violet/emerald SaaS, Inter, rounded cards, pill buttons."*

React mapping: `JobOffers.jsx`, `JobOfferDetails.jsx`, `JobPublicLinkCard.jsx`.

![Recruiter job offers list](screenshots/01-recruiter-job-offers-list.png)
![Job offer form](screenshots/02-job-offer-form.png)
![Job offer details](screenshots/03-job-offer-details.png)
![Copy public link](screenshots/04-copy-public-link.png)
![Disable / archive a job](screenshots/05-job-offer-disable-archive.png)
""",
    "MVC_MAPPING.md": """
## Upgrade — MVC additions (Job Offers)

| Layer | Files |
|-------|-------|
| **Model** | `schemas/job.py` (`ApplicantOut`, new `JobOfferOut` fields), `models/job.py` (`is_active`, `archived_at`); frontend `services/jobApi.js` (disable/enable/archive/listJobApplicants) |
| **View** | `pages/JobOffers.jsx`, `pages/JobOfferDetails.jsx`, `components/recruiter/JobPublicLinkCard.jsx` |
| **Controller** | `services/job_service.py` (`_attach_meta`, auto-link, disable/enable/archive), `routers/job.py` (new routes) |
""",
    "SPRINT_REPORT.md": """
## Upgrade — Job Offers (report)

Delivered auto public link on create, disable/enable/archive, enriched
`JobOfferOut` (is_active/archived_at/public_slug/applicants_count), and the
recruiter list/detail management UI. Backend covered by `check_upgrade_api.py`
(59/59) plus the original `check_jobs_api.py` (21/21). Frontend `npm run build`
clean, `npm run lint` clean.

""" + WARNING,
    "README.md": """
## Upgrade — Job Offer management & sharing

Every job now auto-generates a shareable public link on creation, and recruiters
can copy/regenerate it, disable/enable a job, and archive it. The list and detail
pages show an applicant count and a manage-action row. See SPRINT_ARCHITECTURE.md.
""",
}

# ---------------------------------------------------------------------------
# Sprint 7 — Applications
# ---------------------------------------------------------------------------
S[7] = {
    "folder": "sprint-07-applications",
    "SPRINT_ARCHITECTURE.md": """
## Upgrade — Applicants, matching & candidate details

- **Enriched applicants.** `GET /jobs/{id}/applications` (owner-only) returns
  `ApplicantOut`: candidate avatar/name/email/headline/location, CV link, status,
  source, applied date and the **live matching score** (+ explanation), ranked.
  Implemented in `application_service.list_applicants_for_job`.
- **Matching alias.** `GET /jobs/{id}/matching` mirrors `/matching/job/{id}`.
- **Candidate details for recruiter.** `GET /recruiter/candidates/{id}` returns the
  candidate profile, skills/experience (from the latest CV), CV link and their
  application history **to this recruiter's jobs** — gated 403 unless the candidate
  applied to one of the recruiter's jobs (privacy).
- **Duplicate guard** unchanged for platform applies (409); recruiters/admins are
  still blocked from `POST /applications` by the role guard.
""",
    "SPRINT_FOLDER_STRUCTURE.md": """
## Upgrade — files touched (Applications)

```
backend/app/services/application_service.py  list_applicants_for_job (enriched)
backend/app/services/recruiter_service.py    get_candidate_for_recruiter
backend/app/schemas/job.py                   ApplicantOut
backend/app/schemas/recruiter.py             RecruiterCandidateDetailOut (+ application item)
backend/app/routers/job.py                   GET /jobs/{id}/applications, /matching
backend/app/routers/recruiter.py             GET /recruiter/candidates/{id}
frontend/src/components/recruiter/ApplicantsList.jsx        (NEW)
frontend/src/components/recruiter/ApplicantMatchCard.jsx    (NEW)
frontend/src/pages/RecruiterCandidateDetailsPage.jsx       (NEW)
frontend/src/services/jobApi.js / recruiterApi.js          (new calls)
```
""",
    "SPRINT_IMPLEMENTATION_PLAN.md": """
## Upgrade — steps completed (Applications)

1. `list_applicants_for_job` joins candidate profile + latest CV + match score.
2. `ApplicantOut` schema + `GET /jobs/{id}/applications` route.
3. `get_candidate_for_recruiter` with the "applied-to-your-job" 403 gate.
4. Frontend `ApplicantsList` + `ApplicantMatchCard` (sort by match, filter by
   status, status dropdown, CV link, view profile) embedded in job details.
5. `RecruiterCandidateDetailsPage` for the full candidate view.
6. Tests: `check_upgrade_api.py` covers applicants + matching + candidate details +
   cross-recruiter isolation — green.
""",
    "STITCH_DESIGN.md": """
## Stitch — Applicants & candidate details (upgrade)

Reuses the approved design system. The applicants panel is a ranked list of
applicant cards: avatar, name/email, headline, location, applied-ago, a coloured
**match-score** pill, status badge, CV button, "View profile" and a status select.
The candidate-details page is a profile header + skills/experience + an
"Applications to your jobs" rail with per-job match scores.

Prompt used to frame the layout: *"Recruiter applicants list with match-score
pills and status controls, plus a candidate profile page (skills, experience, CV,
application history with match score); violet/emerald SaaS, Inter, rounded cards."*

React mapping: `ApplicantsList.jsx`, `ApplicantMatchCard.jsx`,
`RecruiterCandidateDetailsPage.jsx`.

![Job applicants list](screenshots/01-job-applicants-list.png)
![Applicant matching score](screenshots/02-applicant-matching-score.png)
![Candidate details for recruiter](screenshots/03-candidate-details-for-recruiter.png)
![Application status update](screenshots/04-application-status-update.png)
""",
    "MVC_MAPPING.md": """
## Upgrade — MVC additions (Applications)

| Layer | Files |
|-------|-------|
| **Model** | `schemas/job.py` (`ApplicantOut`), `schemas/recruiter.py` (`RecruiterCandidateDetailOut`); frontend `services/jobApi.js`, `services/recruiterApi.js` |
| **View** | `components/recruiter/ApplicantsList.jsx`, `components/recruiter/ApplicantMatchCard.jsx`, `pages/RecruiterCandidateDetailsPage.jsx` |
| **Controller** | `services/application_service.py` (`list_applicants_for_job`), `services/recruiter_service.py` (`get_candidate_for_recruiter`), `routers/job.py`, `routers/recruiter.py` |
""",
    "SPRINT_REPORT.md": """
## Upgrade — Applications (report)

Recruiters now see enriched applicants with live matching scores, update status,
and open a privacy-gated candidate-details page. Verified by `check_upgrade_api.py`
(applicants list has score + email; status update; candidate details list the
application; recruiter B blocked 403) plus original `check_applications_api.py`
(20/20). Frontend build + lint clean.

""" + WARNING,
    "README.md": """
## Upgrade — Applicants & candidate details

The job detail page now lists applicants with their matching score, lets the
recruiter change status and open a candidate's full profile (gated to candidates
who applied to that recruiter's jobs).
""",
}

# ---------------------------------------------------------------------------
# Sprint 10 — Public Job Links
# ---------------------------------------------------------------------------
S[10] = {
    "folder": "sprint-10-public-links",
    "SPRINT_ARCHITECTURE.md": """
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
""",
    "SPRINT_FOLDER_STRUCTURE.md": """
## Upgrade — files touched (Public Links)

```
backend/app/services/public_service.py  regenerate_link, dup-by-email guard, availability
backend/app/routers/public.py           PUT /jobs/{id}/public-link/regenerate
backend/app/schemas/public.py           JobLinkOut.regenerated_at; PublicJobOut status/is_active
backend/app/models/job_link.py          regenerated_at
frontend/src/components/public/PublicApplicationFlow.jsx   (NEW, role-aware)
frontend/src/components/recruiter/JobPublicLinkCard.jsx    (NEW)
frontend/src/pages/PublicJob.jsx        uses PublicApplicationFlow
frontend/src/pages/Register.jsx         honours return URL (state.from)
frontend/src/services/publicApi.js      regeneratePublicLink
```
""",
    "SPRINT_IMPLEMENTATION_PLAN.md": """
## Upgrade — steps completed (Public Links)

1. `regenerated_at` column + `regenerate_link` service + route.
2. Availability checks (disabled/closed/archived -> 404) on view + apply.
3. Duplicate-by-email guard on anonymous apply (409).
4. `JobPublicLinkCard` (copy + regenerate) on job details.
5. `PublicApplicationFlow` role-aware section + Register/Login return-URL support.
6. Tests: `check_upgrade_api.py` (regenerate, old slug dies, dup apply, disabled
   hidden) + original `check_public_api.py` (20/20) — green.
""",
    "STITCH_DESIGN.md": """
## Stitch — Public job & apply flow (upgrade)

Reuses the approved public-page design (slim top bar, job card, skills, apply
section). The apply section is now role-aware:

- **Guest**: "Sign in to apply" / "Create candidate account" (returns to the job),
  plus an optional "apply with just your email".
- **Candidate**: one-click apply, or "Already applied".
- **Recruiter / Admin**: a blocked notice.

Prompt used to frame the layout: *"Public job posting page with a role-aware apply
panel: sign-in/register CTA for guests, one-click apply for candidates, blocked
notice for recruiters/admins; clean violet/emerald, Inter."*

React mapping: `PublicJob.jsx`, `PublicApplicationFlow.jsx`,
`recruiter/JobPublicLinkCard.jsx`.

![Public job page](screenshots/01-public-job-page.png)
![Public apply — not logged in](screenshots/02-public-apply-not-logged-in.png)
![Public apply — candidate](screenshots/03-public-apply-candidate.png)
![Public apply — blocked recruiter](screenshots/04-public-apply-blocked-recruiter.png)
![Public apply — blocked admin](screenshots/05-public-apply-blocked-admin.png)
""",
    "MVC_MAPPING.md": """
## Upgrade — MVC additions (Public Links)

| Layer | Files |
|-------|-------|
| **Model** | `models/job_link.py` (`regenerated_at`), `schemas/public.py`; frontend `services/publicApi.js` (`regeneratePublicLink`) |
| **View** | `pages/PublicJob.jsx`, `components/public/PublicApplicationFlow.jsx`, `components/recruiter/JobPublicLinkCard.jsx` |
| **Controller** | `services/public_service.py` (`regenerate_link`, availability, dup guard), `routers/public.py`; frontend Login/Register return-URL logic |
""",
    "SPRINT_REPORT.md": """
## Upgrade — Public Job Links (report)

Links regenerate (old slug dies), anonymous applies are de-duplicated by email,
and disabled/archived jobs are hidden from the public link. The public apply flow
is role-aware (guest -> auth with return URL; candidate -> one-click;
recruiter/admin -> blocked). Verified by `check_upgrade_api.py` + original
`check_public_api.py` (20/20). Frontend build + lint clean.

""" + WARNING,
    "README.md": """
## Upgrade — Regenerate links & role-aware apply

Public links can be regenerated, anonymous applies are de-duplicated by email, and
the public apply experience adapts to the viewer (guest / candidate / recruiter /
admin) with a return-to-job auth flow.
""",
}

# ---------------------------------------------------------------------------
# Sprint 11 — Recruiter Dashboard
# ---------------------------------------------------------------------------
S[11] = {
    "folder": "sprint-11-recruiter-dashboard",
    "SPRINT_ARCHITECTURE.md": """
## Upgrade — Profile dropdown, settings & avatar upload

- **Sidebar focus + profile dropdown.** Profile, Settings and Logout moved out of
  the recruiter sidebar into a top-right avatar **dropdown**
  (`RecruiterProfileDropdown`). The sidebar is now: Dashboard, My Company, Job
  Offers, Applications, Candidates, Matching, Interviews, Notifications.
- **Settings page** (`/recruiter/settings`) with three tabs — **My Profile**
  (name, position, department, phone, gender, bio + avatar), **Account** (email),
  **Security** (password). Mirrors the candidate Sprint-12 settings pattern.
- **Avatar upload** (drag-drop + click, live preview, client + server validation)
  stored under `uploads/avatars/`, served at `/files`. New columns
  `recruiter_profiles.profile_picture_url` + `gender`; fallback recruiter avatars.
- **Endpoints**: `GET/PUT /recruiter/me`, `POST /recruiter/me/avatar`,
  `PUT /recruiter/me/email`, `PUT /recruiter/me/password` (bcrypt; current-password
  re-auth for email/password).
""",
    "SPRINT_FOLDER_STRUCTURE.md": """
## Upgrade — files touched (Recruiter Dashboard)

```
backend/app/models/recruiter.py      profile_picture_url + gender
backend/app/schemas/recruiter.py     RecruiterMeOut/Update, EmailChange, PasswordChange, candidate detail
backend/app/services/recruiter_service.py  me_payload, upsert_me, save_avatar, change_email/password
backend/app/routers/recruiter.py     /me, /me/avatar, /me/email, /me/password, /candidates/{id}
frontend/src/components/dashboard/RecruiterProfileDropdown.jsx  (NEW)
frontend/src/components/dashboard/recruiterChrome.js           (new sidebar + routes)
frontend/src/pages/RecruiterSettingsPage.jsx                  (NEW)
frontend/src/components/recruiter/AvatarUpload.jsx            (NEW)
frontend/src/components/recruiter/RecruiterProfileSettings.jsx / AccountSettings / SecuritySettings (NEW)
frontend/public/avatars/recruiter-*.svg                        (NEW fallbacks)
```
""",
    "SPRINT_IMPLEMENTATION_PLAN.md": """
## Upgrade — steps completed (Recruiter Dashboard)

1. Added `profile_picture_url` + `gender` to the recruiter model + migration.
2. Mirrored the candidate settings service: `/recruiter/me` (GET/PUT upsert),
   avatar upload, email + password change (reusing `candidate_service` avatar
   storage + magic-byte validation).
3. Built `RecruiterProfileDropdown` and moved Profile/Settings/Logout into it;
   refocused the sidebar via `recruiterChrome`.
4. Built `RecruiterSettingsPage` + three tab components + `AvatarUpload`.
5. Wired the dropdown into every recruiter page; added routes
   `/recruiter/settings` and `/recruiter/candidates/:id`.
6. Tests: `check_upgrade_api.py` (me, avatar, email, password, candidate details)
   + original `check_recruiter_api.py` (16/16) — green.
""",
    "STITCH_DESIGN.md": """
## Stitch — Dropdown, settings & avatar (upgrade)

Reuses the approved dashboard shell + design system. New pieces designed against it:

- **Profile dropdown** (top-right): avatar -> card with name/email + My Profile /
  Settings / Logout.
- **Settings page**: left vertical tab list (My Profile / Account / Security) +
  panel; the profile tab has a drag-drop **avatar uploader** with live preview.

Prompt used to frame the layout: *"Recruiter dashboard top-bar avatar dropdown
(My Profile, Settings, Logout) and a settings page with My Profile / Account /
Security tabs and a drag-and-drop avatar uploader with preview; violet/emerald
SaaS, Inter, rounded cards."*

React mapping: `RecruiterProfileDropdown.jsx`, `RecruiterSettingsPage.jsx`,
`AvatarUpload.jsx`, `RecruiterProfileSettings/Account/SecuritySettings.jsx`.

![Recruiter dashboard with profile dropdown](screenshots/01-recruiter-dashboard-dropdown.png)
![Recruiter settings page](screenshots/02-recruiter-settings-page.png)
![Recruiter avatar upload](screenshots/03-recruiter-avatar-upload.png)
""",
    "MVC_MAPPING.md": """
## Upgrade — MVC additions (Recruiter Dashboard)

| Layer | Files |
|-------|-------|
| **Model** | `models/recruiter.py` (`profile_picture_url`, `gender`), `schemas/recruiter.py` (`RecruiterMeOut/Update`, `EmailChange`, `PasswordChange`, candidate-detail schemas); frontend `services/recruiterApi.js` (getMe/updateMe/uploadAvatar/changeEmail/changePassword/getCandidateDetails/resolveAvatarUrl) |
| **View** | `pages/RecruiterSettingsPage.jsx`, `components/recruiter/AvatarUpload.jsx` + 3 settings tabs, `components/dashboard/RecruiterProfileDropdown.jsx` |
| **Controller** | `services/recruiter_service.py` (me_payload/upsert_me/save_avatar/change_email/change_password), `routers/recruiter.py`, `components/dashboard/recruiterChrome.js` (nav + routes) |
""",
    "SPRINT_REPORT.md": """
## Upgrade — Recruiter Dashboard (report)

Profile/Settings/Logout moved into a top-right dropdown; a full settings page
(profile + avatar upload + email + password) was added, mirroring the candidate
Sprint-12 pattern. Verified by `check_upgrade_api.py` (me, avatar upload incl.
non-image rejection, email change with wrong/right password, password change incl.
same-as-current 400, re-login) + original `check_recruiter_api.py` (16/16).
Frontend build + lint clean.

""" + WARNING,
    "README.md": """
## Upgrade — Profile dropdown, settings & avatar

The recruiter sidebar now focuses on work; Profile/Settings/Logout live in a
top-right avatar dropdown. A new settings page edits the profile (with drag-and-drop
avatar upload), email and password.
""",
}


def append_once(path: Path, content: str) -> str:
    if not path.exists():
        path.write_text(content.lstrip("\n") + "\n", encoding="utf-8")
        return f"created {path.name}"
    existing = path.read_text(encoding="utf-8")
    if MARKER in existing and path.name != "SPRINT_REPORT.md":
        # Non-report docs: skip if already applied (report holds the marker).
        pass
    if "## Upgrade" in existing and "Recruiter" in content[:200] is False:
        pass
    # Idempotency: skip if this exact heading block already present.
    head = content.strip().splitlines()[0]
    if head and head in existing:
        return f"skip (already has '{head[:40]}')"
    path.write_text(existing.rstrip() + "\n\n" + content.strip() + "\n", encoding="utf-8")
    return f"appended -> {path.name}"


def main():
    for num, docs in S.items():
        folder = SPRINTS / docs["folder"]
        print(f"\nSprint {num} ({folder.name})")
        for name, content in docs.items():
            if name == "folder":
                continue
            print("  ", append_once(folder / name, content))


if __name__ == "__main__":
    main()
