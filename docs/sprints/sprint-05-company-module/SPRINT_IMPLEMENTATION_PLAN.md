# Sprint 5 — Implementation Plan (Company Module)

The ordered build. **No code is written until STEP 1 (architecture) and STEP 2
(Stitch design) are approved.** Phases map to the requested STEP 3 … STEP 9.

## Phase A — Database (STEP 3)
1. **Model** `app/models/company.py` — `CompanyProfile` with UUID `id`,
   `recruiter_id` Integer FK → `users.id` (unique, NOT NULL, CASCADE, indexed),
   `company_name` (NOT NULL), `industry`, `website`, `location`, `company_size`,
   `description` (Text), `logo_url`, `linkedin_url`, `created_at`, `updated_at`.
2. **Register** the model in `app/models/__init__.py`; add the one-to-one
   back-reference `company_profile` to `app/models/user.py`.
3. **Migration** — `alembic revision --autogenerate -m "create company_profiles
   table"` against `DIRECT_URL`; review (unique index on `recruiter_id`, FK,
   NOT NULL on `company_name`); `alembic upgrade head`.
4. **Verify** the live table with the SQLAlchemy inspector → screenshot
   `01-company-table.png`.

## Phase B — Backend MVC (STEP 4 & 6)
5. **Schemas** `app/schemas/company.py` — `CompanyProfileCreate` (company_name
   required), `CompanyProfileUpdate` (all optional → partial PUT),
   `CompanyProfileOut` (id, recruiter_id, fields, timestamps). Validators: URL
   for `website`/`logo_url`/`linkedin_url`; `company_size` allow-list;
   max-lengths (STEP 6).
6. **Service** `app/services/company_service.py` —
   `get_company_by_recruiter`, `get_company_by_id`, `create_company` (409 if one
   exists), `update_company` (404 if none; partial).
7. **Router** `app/routers/company.py` — `GET/POST/PUT /company/profile` (own,
   `require_role("recruiter")`) + `GET /company/profile/{id}` (any authed).
8. **Mount** the router in `app/main.py`. Verify in Swagger → `02-company-api.png`.

## Phase C — Frontend MVC (STEP 5)
9. **API client** `src/services/companyApi.js` — `getMyCompany`, `createCompany`,
   `updateCompany`, `getCompanyById` (reuse the `authApi` axios instance).
10. **Form** `src/components/company/CompanyProfileForm.jsx` — controlled inputs
    for every field (company_size as a `<select>`), client-side validation, submit.
11. **Page** `src/pages/CompanyProfile.jsx` — load company; choose create/edit;
    render the company header + form inside the shared recruiter `DashboardLayout`.
12. **Route** — add protected `/company/profile` in `src/App.jsx`.
13. **Dashboard integration** — in `src/pages/RecruiterDashboard.jsx`, repoint the
    "Company" sidebar nav item and the "Manage Company" quick action to
    `/company/profile` (the recruiter's personal profile stays reachable). This is
    the **"My Company"** navigation entry.

## Phase D — Testing (STEP 7)
14. `backend/check_company_api.py` (stdlib, fresh throwaway recruiter each run):
    create (201), update partial (200), retrieve own + by id (200), validation
    failures (missing name 422, bad website 422, bad size 422), unauthorized
    (no token 401), forbidden (candidate 403), duplicate (409), unknown id (404).
15. Playwright UI capture `docs/tools/capture_screenshots_sprint05.py`: register
    recruiter → dashboard → Company → create → save → reload persists → Swagger.

## Phase E — Docs, screenshots & PDF (STEP 8 & 9)
16. Update `MVC_MAPPING.md` with the real files; add Sprint 5 code-screenshot jobs
    to `capture_code_screenshots.py`.
17. Capture screenshots (STEP 8):
    `01-company-table.png`, `02-company-api.png`, `03-company-profile-empty.png`,
    `04-company-profile-filled.png`, `05-company-edit.png`,
    `06-company-dashboard-link.png`, `07-company-mobile.png` (Stitch),
    `08-company-mvc-flow.png`, plus MVC code shots.
18. Write `SPRINT_REPORT.md`; register Sprint 5 in `docs/tools/build_pdf.py`
    (`SPRINTS[5] = ("sprint-05-company-module", "Company Module")`);
    run `build_pdf.py 5` → `sprint-05-company-module.pdf` (STEP 9).

## Screenshots planned (STEP 8)
| File | Shows |
|------|-------|
| `01-company-table.png` | `company_profiles` live structure (Supabase / inspector) |
| `02-company-api.png` | Swagger `Company` endpoints |
| `03-company-profile-empty.png` | Company page in CREATE mode (empty form) |
| `04-company-profile-filled.png` | Form filled before submit |
| `05-company-edit.png` | Saved company (EDIT mode, header + prefilled) |
| `06-company-dashboard-link.png` | Recruiter dashboard "Company" nav → company page |
| `07-company-mobile.png` | Mobile company profile (Stitch / responsive) |
| `08-company-mvc-flow.png` | The end-to-end MVC flow diagram |
| `09-company-stitch-desktop.png` | Approved Stitch desktop design |

## Done-when (STEP 9)
All exit criteria in `SPRINT_ARCHITECTURE.md` §10 are checked, tests pass, and the
PDF contains Architecture, Stitch, MVC, Backend, Frontend, Screenshots, Testing,
and a Verification checklist.
