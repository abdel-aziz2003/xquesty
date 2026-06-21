# Stitch MCP Design — Sprint 17: Advanced Admin Control Center

Designed Stitch-first on the XQuesty brand system before any code. Project
`projects/10981221022030183173`, design system `assets/12818573245432219414`
(violet #6d28d9, emerald #059669, ink #1f2937, Inter, rounded-2xl, soft shadows).

## Screens generated (11 Stitch screens → 15 required shots)
| Stitch id | Device | Screen | Used for shot |
|-----------|--------|--------|---------------|
| `c23cebc772be49798e279190007c6d84` | Desktop | Admin Users (sidebar w/o Settings, profile dropdown open) | 01, 02, 04 |
| `ff26c239234840a5b952fa8033c1580a` | Desktop | Edit User modal (status/password/danger-zone) | 03 |
| `f3b1a4d9ebb14603a1a1f0b35aa3bd3a` | Desktop | Settings layout — My Profile + avatar upload | 05, 06, 14 |
| `d7f893e7da014129a7acc63ce55a67bf` | Desktop | Settings — Admin Users (self-row locked) | 07 |
| `ecb896e7c41042ff8e9fc9cd2711cc52` | Desktop | Settings — API Keys (masked) | 08 |
| `8027bfc28a864c0f9de44aa0cb27b03b` | Desktop | Jobs management | 09 |
| `d536ff33cc174f80951a959ac85b5b6e` | Desktop | Job Details + applicants + matching | 10 |
| `b0824d5b2f21407e9d88584752aa9bdc` | Desktop | Companies management | 11 |
| `bf782c897bf24ced918bddd38bb4196e` | Desktop | Company Details (jobs/apps/matching) | 12 |
| `9bf4f2fe27314ecebb37fd8e461b65d6` | Desktop | Matching Records + filters | 13 |
| `f92c87369fd047528c43f17f9709cc2f` | Mobile | Admin Users (cards + dropdown + bottom nav) | 15 |

## The redesigned admin shell
![Admin Users page](screenshots/01-admin-users-page.png)
New sidebar: **Dashboard · Users · Candidates · Recruiters · Companies · Jobs ·
Applications · Matching Records · API Keys** — **no Settings**. Top-right avatar
opens the **profile dropdown** (My Profile · Settings · Logout). Users list shows
avatar + name + email + role badge + status + headline + joined; **no admins**.
![Profile dropdown](screenshots/04-profile-dropdown.png)
![Search & filters](screenshots/02-admin-user-search-filter.png)

## Edit user (modal)
![Edit user](screenshots/03-admin-user-edit.png)
Edit name/email/headline/status, reset password, and a red **Danger zone**
(delete with confirm). Role is read-only.

## Settings layout (secondary sidebar)
![Settings — My Profile + avatar upload](screenshots/05-admin-settings-layout.png)
A distinct settings area: **My Profile · Admin Users · API Keys · Security** with
a "← Back to dashboard" link. My Profile includes the **avatar uploader**
(drag-and-drop + choose file + preview), profile fields, and change-password.
![Avatar upload](screenshots/14-avatar-upload.png)

### Settings → Admin Users
![Admin Users (settings)](screenshots/07-admin-users-settings.png)
Manage admin accounts; the **current admin's own row is locked** (can't
disable/delete; password changed from Security).

### Settings → API Keys
![API Keys](screenshots/08-api-keys-settings.png)
Masked keys (`sk-••••abcd`), add/update/delete, with the "encrypted & never shown
in full" security note.

## Jobs & Companies control
![Jobs](screenshots/09-admin-jobs-page.png)
![Job details + applicants + matching](screenshots/10-admin-job-details-applicants.png)
![Companies](screenshots/11-admin-companies-page.png)
![Company details](screenshots/12-admin-company-details.png)

## Matching records
![Matching records](screenshots/13-matching-records.png)
Candidate × job × company with overall + Skills/Experience/Education sub-scores,
explanation, and score-range/company/job/candidate/recruiter filters.

## Mobile
![Mobile admin users](screenshots/15-mobile-admin-users.png)
Card list, filter pills, search, profile dropdown, bottom tab bar.

## React mapping (planned)
Each screen maps to a View in `pages/admin/` + `components/admin/` over the shared
`DashboardLayout` (admin shell) or the new `AdminSettingsLayout` (settings). Tables
bind to the §2 endpoints; badges/pills/score bars reuse the dashboard widgets and
brand tokens shown here. Avatars resolve via `utils/avatars.js` (uploaded path or
role/gender fallback asset).
