# Stitch MCP Design — Sprint 3: Candidate Dashboard

> **Why this chapter exists.** Per the project's permanent frontend rule, every
> sprint with frontend work is **designed in Google Stitch first**, the design is
> approved, and only then is the React built. This chapter records the Stitch
> design for the **professional Candidate Dashboard** that replaced the old
> placeholder dashboard, and shows how the React implementation maps to it.

## 1. What was designed

The original Sprint 3 dashboard was a minimal placeholder (email/role cards + a
"My Profile" link). It was redesigned in Stitch into a **professional SaaS
candidate dashboard** in the style of Linear / Stripe / Vercel, on the approved
XQuesty brand (violet `#6d28d9`, emerald `#059669`, Inter, soft-shadow
rounded-2xl cards on a light `#f8f7fc` surface).

**Each role now has its own dashboard.** This sprint owns the **candidate**
dashboard; Sprint 4 owns the recruiter one. A role dispatcher (`Dashboard.jsx`)
sends each signed-in user to the dashboard for their role.

## 2. Stitch project & design system

| Item | Value |
|------|-------|
| Stitch project | `projects/10981221022030183173` — "XQuesty — Recruiting Platform UI" |
| Design system | `assets/12818573245432219414` — "XQuesty Brand" (violet `#6d28d9`, emerald `#059669`, Inter, `ROUND_EIGHT`) |
| Candidate Dashboard — Desktop | screen `03455b5945c04a119bcd4f9fcfdaf53d` |
| Candidate Dashboard — Mobile | screen `578fc5072485447789369c18b271a12c` |

Both screens were generated with `mcp__stitch__generate_screen_from_text`
against the shared design system, then the screenshots + HTML were downloaded for
grounding the React build.

## 3. Prompt sent to Stitch (desktop)

> Design a professional SaaS Candidate Dashboard for XQuesty, an AI recruiting
> platform … Fixed left **sidebar** (logo + nav: Dashboard·active, My
> Applications, Recommended Jobs, My Profile, CV/Documents, Messages, Settings +
> user mini-card) + main content on light surface. **Top bar**: search,
> notification bell (emerald dot), avatar. Content: **Welcome** "Welcome back,
> Amelia 👋" + "Complete your profile" pill; **4 status cards** (Applications 12,
> In Review 5, Interviews 3, Offers 1) with emerald trends; **profile completion**
> 75% violet ring + checklist; **recommended jobs** 3 cards with "92% match"
> badges + Apply; **recent activity** timeline; **quick actions** Upload CV / Edit
> Profile / Browse Jobs / Update Skills. Linear/Stripe/Vercel quality.

The mobile prompt requested the same content as a single scrollable column with a
sticky top bar + **bottom tab bar** (Home·active, Applications, Jobs, Profile,
Messages), a 2×2 stat grid, and 2×2 quick-action grid.

## 4. Generated designs (approved)

![Candidate Dashboard — Desktop (Stitch)](screenshots/18-candidate-dashboard-desktop.png)

![Candidate Dashboard — Mobile (Stitch)](screenshots/19-candidate-dashboard-mobile.png)

## 5. Component hierarchy

```
CandidateDashboard (page, VIEW)
└─ DashboardLayout (shared shell)
   ├─ Sidebar (desktop, lg+)  — Logo + NavLink[] + user card + logout
   ├─ Top bar (desktop)       — title + search + bell + avatar
   ├─ Mobile top bar (<lg)    — hamburger + logo + bell + avatar
   ├─ Slide-over drawer (<lg) — same nav as the sidebar
   ├─ Bottom tab bar (<lg)    — 5 mobileNav items
   └─ <main> children:
      ├─ Welcome section        (greeting + "Complete your profile")
      ├─ Stat row               4 × StatCard (grid-cols-2 / lg:grid-cols-4)
      ├─ Two-column grid
      │  ├─ left:  CompletionCard (ProgressRing 75% + checklist)
      │  │         + Recommended jobs (3 × Card)
      │  └─ right: Recent Activity timeline + "Go Premium" upsell
      └─ Quick Actions          4 × QuickActionTile
```

Shared building blocks live in `components/dashboard/`:
`DashboardLayout.jsx`, `DashboardWidgets.jsx` (`StatCard`, `ProgressRing`,
`CompletionCard`, `QuickActionTile`, `Card`, `SectionHeader`, `Avatar`), and
`DashboardIcons.jsx` (inline SVG, no icon library).

## 6. Responsive strategy

One responsive React implementation reproduces both Stitch device designs:

| Breakpoint | Navigation | Stat grid | Quick actions |
|------------|------------|-----------|---------------|
| `< lg` (mobile/tablet) | sticky top bar + hamburger **drawer** + fixed **bottom tab bar** | `grid-cols-2` | `grid-cols-2` |
| `≥ lg` (desktop) | fixed 260px **sidebar** + fixed top bar | `lg:grid-cols-4` | `lg:grid-cols-4` |

The sidebar is `hidden lg:flex`; the mobile chrome is `lg:hidden`; the content
area shifts with `lg:ml-64`. This matches the Stitch desktop (sidebar) and mobile
(bottom-nav) mockups from a single component tree.

## 7. How the React maps to the Stitch design

| Stitch element | React | Notes |
|----------------|-------|-------|
| Material Symbols icons | inline SVG in `DashboardIcons.jsx` | matches the repo's no-icon-library convention (`landing/Icons.jsx`) |
| Stitch `primary` / `tertiary` tokens | `bg-brand` / `text-accent` Tailwind v4 tokens | the approved brand tokens from `index.css` |
| circular SVG progress ring | `ProgressRing` (computed `strokeDasharray`/`offset`) | 75% candidate / 60% recruiter |
| sidebar + top bar shell | `DashboardLayout` (shared) | one shell, two role dashboards |
| placeholder names/photos | initials `Avatar` + signed-in user's email handle | no external image dependency |

**Honest scope:** the dashboard data (stats, jobs, activity) is presentational
placeholder content. Live data and the secondary destinations (My Applications,
Recommended Jobs browse, CV/Documents, Messages) light up as their modules ship
in later sprints; today those nav items are honest logged no-ops, while
**Dashboard** and **My Profile** route for real.
