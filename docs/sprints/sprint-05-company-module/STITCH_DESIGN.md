# Stitch MCP Design — Sprint 5: Company Profile

> **Why this chapter exists.** Per the project's permanent frontend rule, every
> sprint with frontend work is **designed in Google Stitch first**, approved, and
> only then built in React. This chapter records the Stitch design for the
> **Company Profile page** and how the React implementation will map to it.

## 1. What was designed

A professional SaaS **Company Profile page** where a recruiter creates and manages
their company, in the style of Linear / Stripe / Vercel, on the approved XQuesty
brand (violet `#6d28d9`, emerald `#059669`, Inter, soft-shadow rounded-2xl cards
on a light `#f8f7fc` surface). The page lives inside the **same recruiter shell**
(sidebar + top bar) as the recruiter dashboard, with **Company** active.

## 2. Stitch project & design system

| Item | Value |
|------|-------|
| Stitch project | `projects/10981221022030183173` — "XQuesty — Recruiting Platform UI" |
| Design system | `assets/12818573245432219414` — "XQuesty Brand" (violet `#6d28d9`, emerald `#059669`, Inter, `ROUND_EIGHT`) |
| Company Profile — Desktop | screen `5926ac6b152d40a8908886176d08a0eb` |
| Company Profile — Mobile | screen `4aed1c76e8104a0dad5660009e98c93b` |

Both screens were generated with `mcp__stitch__generate_screen_from_text` against
the shared design system; the screenshots + HTML were downloaded for grounding the
React build (`docs/design-review/company/`).

## 3. Prompt sent to Stitch (desktop)

> Design a professional SaaS **Company Profile page** for XQuesty … Fixed left
> **sidebar** (identical to the recruiter dashboard) with "+ Post a Job" + nav
> (Dashboard, Job Postings, Candidates, Pipeline, **Company · active**, Messages,
> Settings) + user mini-card. **Top bar**: title "Company Profile", search, bell,
> avatar. Content: **Company header** card (large logo tile, company name, industry,
> meta chips — website / location / company size — and an "Edit company" button);
> **About Company** card; **Social Links** card (LinkedIn + Website); **Profile
> Completion** card (violet 80% ring + checklist: logo ✓, description ✓, website ✓,
> size ✓, LinkedIn ☐); **Quick Actions** (Edit Company, Post a Job, View
> Candidates). Linear/Stripe/Vercel quality, generous whitespace.

The mobile prompt requested the same content as a single scrollable column with a
sticky top bar + **bottom tab bar** (Home, Jobs, Candidates, **Company · active**,
Messages), a centered company header, the completion ring, About, Social Links and
Quick Actions stacked.

## 4. Generated designs (approved)

![Company Profile — Desktop (Stitch)](screenshots/09-company-stitch-desktop.png)

![Company Profile — Mobile (Stitch)](screenshots/10-company-stitch-mobile.png)

## 5. Component tree

```
CompanyProfile (page, VIEW)
└─ DashboardLayout (shared recruiter shell — sidebar/topbar/drawer/bottom-nav)
   └─ <main> children:
      ├─ Company header card
      │   ├─ Logo tile
      │   ├─ Company name (h1) + industry
      │   ├─ Meta chips: website (globe) · location (pin) · size (people)
      │   └─ "Edit company" button  → toggles CompanyProfileForm
      ├─ Two-column grid
      │  ├─ left (wider):
      │  │   ├─ About Company card (description)
      │  │   └─ Social Links card (LinkedIn, Website)
      │  └─ right (narrower):
      │      ├─ CompletionCard (ProgressRing 80% + checklist)   [shared widget]
      │      └─ Quick Actions card (Edit Company, Post a Job, View Candidates)
      └─ CompanyProfileForm (create/edit mode)  — controlled inputs for every field
```

Reuses the shared `components/dashboard/` building blocks from Sprints 3–4:
`DashboardLayout`, `CompletionCard`/`ProgressRing`, `Card`, `SectionHeader`,
`QuickActionTile`, `Avatar`, and the inline-SVG `DashboardIcons` (a few company
icons — globe, map-pin, building, LinkedIn — will be added to that set).

## 6. Responsive strategy

One responsive React implementation reproduces both Stitch device designs:

| Breakpoint | Navigation | Header | Columns |
|------------|------------|--------|---------|
| `< lg` (mobile) | sticky top bar + hamburger **drawer** + fixed **bottom tab bar** | logo/name centered, meta rows stacked, full-width "Edit company" | single column (completion → about → social → quick actions) |
| `≥ lg` (desktop) | fixed 260px **sidebar** (Company active) + fixed top bar | logo left, name/industry/chips inline, "Edit company" right | two columns: about/social (wide) + completion/quick-actions (narrow) |

The sidebar is `hidden lg:flex`; mobile chrome is `lg:hidden`; the content shifts
with `lg:ml-64` — the same shell used by the dashboards, so the company page is
visually consistent with the rest of the recruiter portal.

## 7. How the React will map to the Stitch design

| Stitch element | React | Notes |
|----------------|-------|-------|
| Material Symbols icons | inline SVG in `DashboardIcons.jsx` | add globe/map-pin/building/LinkedIn to the existing set |
| Stitch `primary` / `tertiary` tokens | `bg-brand` / `text-accent` Tailwind v4 tokens | the approved brand tokens from `index.css` |
| company header chips | small `inline-flex` chips with a leading icon | website / location / size, fed from the company record |
| circular SVG completion ring | shared `ProgressRing` / `CompletionCard` | % derived from how many fields are filled |
| "Edit company" button | toggles `CompanyProfileForm` (create/edit) | same one-page-two-modes pattern as candidate/recruiter profiles |
| placeholder logo/name | initials/`logo_url` if present, else a brand tile | no external image dependency required |

**Honest scope:** the completion checklist and quick actions reflect real fields;
"Post a Job" / "View Candidates" are honest logged no-ops until the Jobs module
(Sprint 6) and candidate browsing ship. The company created here is the entity
that **future job offers will belong to**.
