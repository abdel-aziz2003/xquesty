# Stitch MCP Design — Sprint 10: Public Job Page

Designed in Google Stitch first. Project `projects/10981221022030183173`, design
system `assets/12818573245432219414` (XQuesty Brand).

## Screens generated
| Screen | Device | Stitch id |
|--------|--------|-----------|
| Public job posting | Desktop | `f9c11178afb949cbb134fd7eb50db376` |
| Public job posting | Mobile | `b626eed687e94a0eaa196a9e77d57e38` |

## Prompt (summary)
A public careers-style page (no app sidebar): slim top bar (logo + "Powered by
XQuesty"), centered single column — company header card (logo, name, job title,
meta chips, salary, "Apply now"), "About the role" card, "Required skills" pills,
and an apply form card (Full name, Email, Cover letter, "Submit application",
"No account needed").

## Generated designs
![Public Job — Desktop (Stitch)](screenshots/09-stitch-public-job-desktop.png)
![Public Job — Mobile (Stitch)](screenshots/10-stitch-public-job-mobile.png)

## Component hierarchy
```
PublicJob (VIEW, no DashboardLayout)
├─ slim public top bar (logo + "Powered by XQuesty")
├─ header card (company_name, title, meta chips, salary, "Apply now" -> #apply)
├─ About the role card
├─ Required skills pills
└─ #apply card -> PublicApplicationForm (name, email, cover letter, submit)
```

## Responsive strategy
The page is intentionally chrome-free (no sidebar/bottom-nav) so it works for
external visitors. Desktop: centered max-width ~3xl column. Mobile: full-width
single column, full-width "Apply now"/"Submit" buttons. One component renders both.

## React mapping
`PublicJob` lives **outside** `RequireAuth` (truly public). It calls
`publicApi.getPublicJob(slug)` (works logged-out — no token attached) and renders
`PublicApplicationForm`, which posts to `/public/jobs/{slug}/apply` and shows a
success state on submit. The recruiter generates the link via the "Share link"
button on the job-details page (`POST /jobs/{id}/public-link`).

## Stitch — Public job & apply flow (upgrade)

Reuses the approved public-page design (slim top bar, job card, skills, apply
section). The apply section is now role-aware:

- **Guest**: "Sign in to apply" / "Create candidate account" (returns to the job),
  plus an optional "apply with just your email".
- **Candidate**: one-click apply, or "Already applied".
- **Recruiter / Admin**: a blocked notice.

Prompt used to frame the layout: *"Public job posting page with a role-aware apply
panel: sign-in/register CTA for guests, one-click apply for candidates, blocked
notice for recruiters/admins; clean violet/emerald, Inter."*

React mapping: `PublicJob.jsx`, `PublicApplicationFlow.jsx`,
`recruiter/JobPublicLinkCard.jsx`.

![Public job page](screenshots/01-public-job-page.png)
![Public apply — not logged in](screenshots/02-public-apply-not-logged-in.png)
![Public apply — candidate](screenshots/03-public-apply-candidate.png)
![Public apply — blocked recruiter](screenshots/04-public-apply-blocked-recruiter.png)
![Public apply — blocked admin](screenshots/05-public-apply-blocked-admin.png)
