# Stitch MCP Design — Sprint 15: Admin Panel

Designed in Google Stitch first. Project `projects/10981221022030183173`, design
system `assets/12818573245432219414` (XQuesty Brand).

## Screens generated
| Screen | Device | Stitch id |
|--------|--------|-----------|
| Admin Dashboard | Desktop | `3cdacae7aaba44019c6d665d75a61d7c` |
| Admin Dashboard | Mobile | `992afbd015e04c27b2dc1518e6002257` |
| Admin Users | Desktop | `aebdc4a882d54361b6558f7be6e15635` |

## Prompts (summary)
- **Admin dashboard:** admin sidebar (Dashboard/Users/Jobs/Companies/Settings);
  6 stat cards (Total Users, Candidates, Recruiters, Companies, Jobs,
  Applications); recent-users table + a platform-health card.
- **Admin users:** header + search + role filter pills; a table with User
  (avatar/email), Role badge (candidate=violet, recruiter=blue, admin=emerald),
  Status (Active=emerald/Disabled=red), Joined, enable/disable action.

## Generated designs
![Admin Dashboard — Desktop (Stitch)](screenshots/09-stitch-admin-dashboard-desktop.png)
![Admin Dashboard — Mobile (Stitch)](screenshots/10-stitch-admin-dashboard-mobile.png)
![Admin Users — Desktop (Stitch)](screenshots/11-stitch-admin-users-desktop.png)

## Component hierarchy
```
AdminDashboard (VIEW) -> DashboardLayout(admin) + 6 StatCard + recent-users Card + health Card
AdminUsers (VIEW)     -> DashboardLayout(admin,"users") + role filter + table (enable/disable)
AdminJobs / AdminCompanies -> DashboardLayout(admin) + list Card
```

## Responsive strategy
Desktop: admin sidebar + multi-column stats/tables. Mobile: top bar + bottom tab
bar (Home/Users/Jobs/Companies/Settings) + stacked stat grid + lists. The shared
`DashboardLayout` shell drives both via `adminChrome` nav.

## React mapping
Stat tiles bind to `GET /admin/stats`; the users table binds to `GET /admin/users`
with role-filter pills and an enable/disable button calling `PUT
/admin/users/{id}/status`; role/status badge colors mirror the Stitch design.
Admins reach the panel because `Dashboard.jsx` dispatches role `admin` →
`AdminDashboard`.
