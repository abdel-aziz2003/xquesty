# Stitch MCP Design — Sprint 12: Candidate Dashboard & Settings Upgrade

Per the permanent Stitch-first workflow, the new candidate UI was designed in
**Google Stitch** before any React was written. Project
`projects/10981221022030183173`, design system `assets/12818573245432219414`
("XQuesty Brand": violet `#6d28d9`, emerald `#059669`, Inter, rounded-2xl cards,
soft shadows). Model: Gemini 3.1 Pro (PRO_AGENT), DESKTOP.

## New screens generated this sprint
| # | Screen | Stitch id |
|---|--------|-----------|
| 1 | Candidate Dashboard — profile dropdown open | `abe1bc132cc1480ea46b5c24c5d07bc1` |
| 2 | Candidate Settings — My Profile (drag-drop upload) | `a85d1e61414e46718267e0e25b764b6f` |
| 3 | Recommended Jobs — search + match cards | `a4758490884f484f817079417156ae27` |
| 4 | Job Details — match score + why-it-matches | `1b6363f66a9d4ef89f42d6260f2d019e` |

![Candidate Dashboard + profile dropdown (Stitch)](screenshots/10-stitch-dashboard-dropdown.png)
![Candidate Settings — My Profile + upload (Stitch)](screenshots/11-stitch-settings-profile.png)
![Recommended Jobs — search (Stitch)](screenshots/12-stitch-recommended-jobs.png)
![Job Details (Stitch)](screenshots/13-stitch-job-details.png)

## Prompts (summarised)
- **Dashboard dropdown:** sidebar with ONLY Dashboard / Recommended Jobs / My
  Applications / CV / Resume / Interviews / Notifications (no Profile/Settings/
  Logout); top-right avatar opening a dropdown card with name + email, then My
  Profile / Settings / divider / **Logout** (red).
- **Settings:** left vertical tabs (My Profile active / Account / Security); a
  large circular avatar with a dashed **drag-and-drop** upload zone + live
  preview ("PNG, JPG, WEBP — max 2MB"); form fields Full name / Headline / Phone /
  Location / Gender / Bio; violet "Save changes" pill.
- **Recommended Jobs:** heading + full-width search bar ("Search by job title,
  company, location, or skills") + location/skills filter chips; vertical match
  cards (logo, title, company, meta, circular match-score badge, skill pills,
  View details + Apply); "Best match" ribbon on the top card.
- **Job Details:** header card (company logo, title, meta, salary, circular match
  badge, Apply / Save); two columns — "Why this job matches you" + Description +
  Requirements on the left, an Overview sidebar (employment / experience /
  location / salary) + required-skill pills on the right.

## Component hierarchy (React mirrors the design)
```
DashboardLayout(profileMenu=<CandidateProfileDropdown/>)   <- dropdown owns My Profile/Settings/Logout
  CandidateSettingsPage
    ├─ tabs: My Profile | Account | Security
    ├─ CandidateProfileSettings -> AvatarUpload (drag-drop + preview + fallback)
    ├─ CandidateAccountSettings (email + current password)
    └─ CandidateSecuritySettings (current + new + confirm)
  CandidateRecommendedJobsPage -> search/filters -> JobCard[] (match badge) -> /candidate/jobs/:id
  CandidateJobDetailsPage -> header(match badge, Apply) + why-matches + description + Overview
```

## Responsive strategy
Shared `DashboardLayout`: desktop fixed sidebar + top bar (search +
`NotificationBell` + profile dropdown); mobile sticky top bar + slide-over drawer
+ bottom tab bar. The settings tab list is a horizontal scroller on mobile and a
vertical list on `lg+`. Job/settings forms collapse to one column on small
screens.

## React mapping notes
- The Stitch avatar dropdown maps to `CandidateProfileDropdown` (self-contained:
  `useAuth` + `getMe` for the avatar/name/email, click-outside + Escape to close).
- The Stitch drag-drop zone maps to `AvatarUpload` (object-URL preview, client
  type/size checks; the server re-validates incl. magic bytes).
- The circular match badges map to a percentage chip coloured by strength
  (`>=75` emerald, `>=50` violet, else grey) from the live `match_score`.

> Note: the original Sprint-12 dashboard desktop/mobile designs
> (`09-…`/`10-stitch-candidate-dashboard-mobile`) remain valid; this upgrade adds
> the four screens above.
