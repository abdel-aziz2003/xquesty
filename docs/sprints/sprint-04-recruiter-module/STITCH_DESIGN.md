# Stitch MCP Design — Sprint 4: Recruiter Dashboard

> **Why this chapter exists.** Per the project's permanent frontend rule, every
> sprint with frontend work is **designed in Google Stitch first**, the design is
> approved, and only then is the React built. This chapter records the Stitch
> design for the **professional Recruiter Dashboard** that replaced the old
> placeholder dashboard, and shows how the React implementation maps to it.

## 1. What was designed

The original Sprint 4 dashboard was a minimal placeholder (email/role cards + a
"My Recruiter Profile" link). It was redesigned in Stitch into a **professional
SaaS recruiter dashboard** in the style of Linear / Stripe / Vercel, on the
approved XQuesty brand (violet `#6d28d9`, emerald `#059669`, Inter, soft-shadow
rounded-2xl cards on a light `#f8f7fc` surface).

**Each role now has its own dashboard.** This sprint owns the **recruiter**
dashboard; Sprint 3 owns the candidate one. A role dispatcher (`Dashboard.jsx`)
sends each signed-in user to the dashboard for their role.

## 2. Stitch project & design system

| Item | Value |
|------|-------|
| Stitch project | `projects/10981221022030183173` — "XQuesty — Recruiting Platform UI" |
| Design system | `assets/12818573245432219414` — "XQuesty Brand" (violet `#6d28d9`, emerald `#059669`, Inter, `ROUND_EIGHT`) |
| Recruiter Dashboard — Desktop | screen `ee2e4778698e4cc6a571bbe205fae92d` |
| Recruiter Dashboard — Mobile | screen `c93f254b2519487f9d1cdc677b31a08c` |

Both screens were generated with `mcp__stitch__generate_screen_from_text`
against the shared design system, then the screenshots + HTML were downloaded for
grounding the React build.

## 3. Prompt sent to Stitch (desktop)

> Design a professional SaaS Recruiter Dashboard for XQuesty … Fixed left
> **sidebar** with a violet "+ Post a Job" button + nav (Dashboard·active, Job
> Postings, Candidates, Pipeline, Company, Messages, Settings) + user mini-card
> (Marcus Reed, Recruiter @ Acme Corp). **Top bar**: search, notification bell
> (emerald dot), avatar. Content: **Welcome** "Welcome back, Marcus 👋" + "Post a
> new job" pill; **4 stat cards** (Active Jobs 8, Total Applicants 142, Interviews
> This Week 12, Positions Filled 4); **candidate pipeline** kanban (Applied 38 /
> Screening 14 / Interview 9 / Offer 3 with mini candidate cards + match %);
> **company profile completion** 60% violet ring + checklist; **recent
> applications** list with status pills (New/Reviewing/Shortlisted) + match %;
> **quick actions** Create Job / View Candidates / Manage Company. Linear/Stripe/
> Vercel quality.

The mobile prompt requested the same content as a single scrollable column with a
sticky top bar + **bottom tab bar** (Home·active, Jobs, Candidates, Pipeline,
Messages), a 2×2 stat grid, and a horizontally scrollable pipeline.

## 4. Generated designs (approved)

![Recruiter Dashboard — Desktop (Stitch)](screenshots/18-recruiter-dashboard-desktop.png)

![Recruiter Dashboard — Mobile (Stitch)](screenshots/19-recruiter-dashboard-mobile.png)

## 5. Component hierarchy

```
RecruiterDashboard (page, VIEW)
└─ DashboardLayout (shared shell)
   ├─ Sidebar (desktop, lg+)  — Logo + "+ Post a Job" CTA + NavLink[] + user card
   ├─ Top bar (desktop)       — title + search + bell + avatar
   ├─ Mobile top bar (<lg)    — hamburger + logo + bell + avatar
   ├─ Slide-over drawer (<lg) — same nav + CTA as the sidebar
   ├─ Bottom tab bar (<lg)    — 5 mobileNav items
   └─ <main> children:
      ├─ Welcome section        (greeting + "Post a new job")
      ├─ Stat row               4 × StatCard (active-jobs stats)
      ├─ Two-column grid
      │  ├─ left:  Candidate Pipeline kanban (4 stage columns + mini cards)
      │  │         + CompletionCard (ProgressRing 60% company profile)
      │  └─ right: Recent Applications list (status pills + match %)
      └─ Quick Actions          Create Job (primary) / View Candidates / Manage Company
```

Shared building blocks live in `components/dashboard/`:
`DashboardLayout.jsx`, `DashboardWidgets.jsx` (`StatCard`, `ProgressRing`,
`CompletionCard`, `QuickActionTile`, `Card`, `SectionHeader`, `Avatar`), and
`DashboardIcons.jsx` (inline SVG, no icon library). These are the **same** shared
components used by the candidate dashboard (Sprint 3) — the two dashboards differ
only in their nav, data and section composition.

## 6. Responsive strategy

One responsive React implementation reproduces both Stitch device designs:

| Breakpoint | Navigation | Stat grid | Pipeline | Quick actions |
|------------|------------|-----------|----------|---------------|
| `< lg` | sticky top bar + hamburger **drawer** + fixed **bottom tab bar** | `grid-cols-2` | horizontal scroll | `grid-cols-1` |
| `≥ lg` | fixed 260px **sidebar** (with "+ Post a Job") + fixed top bar | `lg:grid-cols-4` | 4-column row | `md:grid-cols-3` |

The sidebar is `hidden lg:flex`; the mobile chrome is `lg:hidden`; the content
area shifts with `lg:ml-64`. The pipeline board uses `overflow-x-auto` so it
scrolls horizontally on small screens (matching the Stitch mobile mockup) and
fills four columns on desktop.

## 7. How the React maps to the Stitch design

| Stitch element | React | Notes |
|----------------|-------|-------|
| Material Symbols icons | inline SVG in `DashboardIcons.jsx` | matches the repo's no-icon-library convention |
| Stitch `primary` / `tertiary` tokens | `bg-brand` / `text-accent` Tailwind v4 tokens | the approved brand tokens from `index.css` |
| sidebar "+ Post a Job" CTA | `DashboardLayout` `sidebarCta` prop | candidate dashboard omits this prop |
| kanban pipeline | `PIPELINE` data → stage columns + mini candidate cards | `overflow-x-auto` for mobile |
| status pills (New/Reviewing/Shortlisted) | `STATUS_STYLES` map | violet / gray / emerald |
| circular SVG progress ring | `ProgressRing` 60% (company completion) | shared with candidate |

**Honest scope:** the dashboard data (stats, pipeline, applications) is
presentational placeholder content. Live data and the secondary destinations (Job
Postings, Candidates, Pipeline, Messages) light up as their modules ship in later
sprints; today those nav items are honest logged no-ops, while **Dashboard** and
**Company** (→ recruiter profile) route for real.
