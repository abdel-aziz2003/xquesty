# Stitch MCP Design — Sprint 11: Recruiter Dashboard

The recruiter dashboard UI was **designed and approved in Google Stitch during
the dashboards-redesign** (project `projects/10981221022030183173`, design system
`assets/12818573245432219414`). Sprint 11 does **not** redesign it — it wires the
existing approved layout to live data. The approved designs are reproduced here.

## Approved design (reused)
| Screen | Device | Stitch id |
|--------|--------|-----------|
| Recruiter Dashboard | Desktop | `ee2e4778698e4cc6a571bbe205fae92d` |
| Recruiter Dashboard | Mobile | `c93f254b2519487f9d1cdc677b31a08c` |

![Recruiter Dashboard — Desktop (Stitch, approved)](screenshots/09-stitch-recruiter-dashboard-desktop.png)
![Recruiter Dashboard — Mobile (Stitch, approved)](screenshots/10-stitch-recruiter-dashboard-mobile.png)

## Component hierarchy (unchanged; now data-driven)
```
RecruiterDashboard (VIEW) -> DashboardLayout(recruiter,"dashboard")
  ├─ Welcome + "Post a new job"
  ├─ StatCard ×4         <- dashboard.{active_jobs,total_applicants,new_applications,positions_filled}
  ├─ Candidate Pipeline  <- dashboard.pipeline[] + recent_applications grouped by status
  ├─ CompletionCard      <- derived from has_company / total_jobs / total_applicants / shortlisted
  └─ Recent Applications <- dashboard.recent_applications[]
```

## Responsive strategy
Unchanged from the approved design: desktop sidebar + multi-column; mobile top bar
+ bottom tab bar + stacked sections (the shared `DashboardLayout` shell).

## React mapping
On mount the page calls `GET /dashboard/recruiter` via `dashboardApi`. The four
stat tiles, the pipeline columns (count per stage + the recent applicants whose
status matches), the completion card, and the recent-applications panel all bind
to the live response, with a graceful zero-state while loading or empty.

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
