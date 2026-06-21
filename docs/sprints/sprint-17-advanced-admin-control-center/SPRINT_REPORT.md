# Sprint 17 — Report (Advanced Admin Control Center)

> **Outcome:** The admin area is now a full control center. **47/47 control-center
> API tests pass, 272/272 across the whole backend suite (14 suites), frontend
> build + lint clean, single Alembic head.** No existing feature was changed except
> the deliberate `/admin/users` exclusion of admins.

## 1. What shipped
| Area | Result |
|------|--------|
| Sidebar redesign | Dashboard · Users · Candidates · Recruiters · Companies · Jobs · Applications · Matching Records · API Keys — **Settings removed** |
| Profile dropdown | avatar → My Profile · Settings · Logout |
| Settings layout | secondary sidebar: My Profile · Admin Users · API Keys · Security |
| Users page | non-admins only; All/Candidates/Recruiters filter; search by name/email/headline; view/edit/password/status/delete |
| Admin users | separate (Settings → Admin Users); self can't disable/delete; own password via Security |
| Avatar system | upload (file + drag/drop) + preview; local fallback avatars by role/gender |
| API keys | OpenAI key encrypted (Fernet) + masked `sk-****abcd`; never returned in full |
| Jobs control | list/search/filter, edit, delete, **applicants + matching + candidate links** |
| Companies control | list/search, edit, delete, **company jobs + applications + matching** |
| Matching records | filters (score range, company, job, candidate, recruiter) |

## 2. Database
3 additive migrations folded into `57d9ab212763`: `admin_profiles`, `api_keys`,
and `users.disabled_at`/`disabled_reason`. (`candidate_profiles.gender` already
existed from Sprint 12 — reused.) Single head, applied cleanly.
![admin_profiles](screenshots/18-admin-profiles-table.png)
![api_keys](screenshots/19-api-keys-table.png)

## 3. API
~31 admin endpoints across `admin_users`, `admin_settings`, `admin_jobs`,
`admin_companies`, `admin_matching`, `admin_applications` (all `require_role("admin")`).
![Control Center API](screenshots/17-control-center-api.png)
![Flow](screenshots/16-control-center-flow.png)

## 4. Frontend
Stitch-designed throughout (see STITCH_DESIGN.md). New `AdminShell` +
`AdminSettingsLayout` + `ProfileDropdown` + `AvatarUpload`; 11 admin pages.
![Admin Users (Stitch)](screenshots/01-admin-users-page.png)
![Settings — My Profile + avatar upload (Stitch)](screenshots/05-admin-settings-layout.png)

## 5. Testing
- **Backend:** `check_admin_cc_api.py` — **47/47 passed** (role guards; admins
  excluded from Users; search/filter; user CRUD + password + status + delete;
  admin-users self-protection 400×2; profile + wrong-current-password 400;
  **API keys masked** after save + CRUD; job applicants + matching; company jobs/
  applications/matching; matching records + filters; applications list).
  `check_admin_api.py` updated for the new exclusion — **17/17**.
- **Full suite:** 14 suites, **272 checks, 0 failed** (no regressions).
- **Frontend:** `npm run build` clean; `npm run lint` clean.
- **UI smoke (Playwright):** admin login → control center; sidebar has the 9 items
  and **no Settings**; profile dropdown shows My Profile/Settings/Logout; settings
  My Profile shows the avatar dropzone; API Keys page shows the masked-key note;
  Jobs/Matching pages load.

## 6. Security (rules enforced)
- All `/admin/*` behind `require_role("admin")`.
- **Admins never appear in `/admin/users`** (separate admin-users endpoints).
- Current admin **cannot disable or delete self** (400); own password only via Security.
- **API keys encrypted at rest (Fernet from SECRET_KEY); only masked form returned.**
- Passwords always hashed. Deletes confirmed in the UI and cascade safely (FK CASCADE).
- No candidate/recruiter functionality changed.

## 7. Problems & fixes
- **`/admin/users` previously returned all users** → now excludes admins; the
  legacy admin test + AdminDashboard "recent users" updated accordingly.
- **Old Sprint-15 admin pages removed** (AdminUsers/Jobs/Companies) and the capture
  tool repointed to the new `AdminUsersPage`.
- **Lint:** moved `scoreColor` out of `ScoreBar.jsx` (fast-refresh rule) and
  guarded two mount-effects (`set-state-in-effect`). Lint fully clean.
- **Transient Supabase DNS** on the DB-table render — retried (known flake).

## 8. Verification checklist
- [x] migrations applied (single head `57d9ab212763`)
- [x] ~31 admin endpoints; admins excluded from Users; self-protection
- [x] settings layout + profile dropdown + avatar upload + all admin pages
- [x] API keys encrypted + masked, never returned in full
- [x] 47/47 control-center tests; 272/272 full suite; build + lint clean
- [x] MVC docs + Stitch + screenshots + PDF; global architecture docs updated

## 9. Notes / deferred
- Object storage for avatars (today local `/files/avatars`) and per-row company
  status toggle are future enhancements. The stored OpenAI key is ready for the
  AI features (CV/profile/job analysis) via `api_key_service.get_active_key`.
