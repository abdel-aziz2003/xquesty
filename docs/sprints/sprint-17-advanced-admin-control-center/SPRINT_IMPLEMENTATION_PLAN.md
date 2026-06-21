# Sprint 17 — Implementation Plan (ordered)

> Executed only **after design approval**. Order chosen so existing features never
> break and each layer is testable before the next.

## STEP 1 — Architecture (this doc set) ✅
## STEP 2 — Stitch designs + approval ⏳ (see STITCH_DESIGN.md)

## STEP 3 — Database (3 migrations)
1. `models/admin_profile.py`, `models/api_key.py`; register in `models/__init__.py`.
2. `users` += `disabled_at`, `disabled_reason`; `candidate_profiles` += `gender`.
3. `alembic revision --autogenerate` ×3 (or one combined) → **review** (nullable!) →
   `upgrade head`. Verify single head.

## STEP 4 — Backend
1. `core/crypto.py` — Fernet from `SECRET_KEY` (+ graceful no-crypto fallback).
2. Services: admin_user, admin_admin_user, admin_profile, admin_job,
   admin_company, admin_matching, api_key.
3. Routers: admin_users, admin_settings, admin_jobs, admin_companies,
   admin_matching; mount in `main.py`; ensure `/files/avatars` writable.
4. Update `/admin/users` to exclude admins (+ `q`/`role` filters).
5. **Restart backend (no --reload)**; write + run `check_admin_cc_api.py`; update
   `check_admin_api.py` for the new Users behavior. All green before frontend.

## STEP 5 — Frontend
1. `assets/avatars/*` + `utils/avatars.js`; API clients.
2. `ProfileDropdown` into `DashboardLayout` (admin); new `adminChrome` sidebar
   (no Settings) + settings nav config; `AdminSettingsLayout`.
3. `AvatarUpload` (file + drag/drop + preview).
4. Pages: Users (filters+search), UserEditModal, Jobs + JobDetails, Companies +
   CompanyDetails, MatchingRecords; Settings: MyProfile, AdminUsers, ApiKeys, Security.
5. Routes + role dispatch; `npm run build` + `npm run lint` clean; check responsive.

## STEP 6 — MVC documentation
Fill `MVC_MAPPING.md` with every file + screenshots.

## STEP 7 — Screenshots
Add code/flow/API/table entries to `docs/tools/capture_*` ; render; download Stitch
PNGs (01–15 per the required list; placeholders where a live shot isn't captured).

## STEP 8 — PDF
Register sprint 17 in `build_pdf.py`; build; verify 0 missing refs.

## STEP 9 — Testing & final verification
Run the full backend suite (existing 13 + new control-center suite); frontend
build/lint; migrations applied (single head); update global architecture docs;
present the final report. **Do not start Sprint 18 until approved.**

## Test checklist (STEP 9 must show all green)
list non-admin users · admins excluded from Users · admins appear in Settings →
Admin Users · search name/email/headline · filter candidate/recruiter/all · edit
user · change password · disable user · delete user · cannot delete own admin ·
cannot disable own admin · profile dropdown · settings layout · API key
save/update/delete · key masked after save · jobs list/edit/delete · job
applicants · job matching · companies list/edit/delete · company jobs · company
applicants/matching · avatar upload · fallback avatars · logout.
