# Stitch MCP Design — Sprint 6: Job Offers

Per the permanent rule, the job-offer frontend was designed in Google Stitch
first, then implemented in React. Project `projects/10981221022030183173`, design
system `assets/12818573245432219414` ("XQuesty Brand": violet #6d28d9, emerald
#059669, Inter).

## Screens generated
| Screen | Device | Stitch id |
|--------|--------|-----------|
| Job Postings list | Desktop | `ccf2a6b42fd14ea484321ce4de690f81` |
| Job Postings list | Mobile | `fce9a079ac48411180bb69c00473e547` |
| Job Details | Desktop | `323cd18e8f1f48f6ae717163c6f32156` |
| Create Job Offer (form) | Desktop | `ccc34b205cfd4d3cbdfcc0390abaec4d` |

## Prompts (summary)
- **List:** recruiter sidebar (Job Postings active) + top bar; header "+ New Job";
  status filter pills (All/Open/Draft/Closed); job cards with title, company ·
  location · type chips, status badge (Open=emerald, Draft=gray, Closed=red),
  applicants/posted stats, salary range, skill tags, View + ⋯.
- **Details:** job header (title, chips, status, salary, Edit/Delete/View
  Applicants); two columns — Description + Required Skills (left), Overview +
  Applicants summary (right).
- **Form:** centered card "Create a job offer" with title, description, location,
  employment type, experience level, salary min/max, required-skills tag input,
  status; Publish + Save as draft buttons.

## Generated designs
![Job Postings — Desktop (Stitch)](screenshots/09-stitch-jobs-list-desktop.png)
![Job Postings — Mobile (Stitch)](screenshots/10-stitch-jobs-list-mobile.png)
![Job Details — Desktop (Stitch)](screenshots/11-stitch-job-details-desktop.png)
![Create Job Offer — Desktop (Stitch)](screenshots/12-stitch-job-form-desktop.png)

## Component hierarchy
```
JobOffers (VIEW) -> DashboardLayout(recruiter, "postings") + status filter + Card[] (job rows)
JobOfferDetails (VIEW) -> DashboardLayout + header Card + Description/Skills Cards + Overview Card
JobOfferForm (VIEW) -> DashboardLayout + Card(form: inputs/selects/number/skills) + Publish/Draft
```
Shared shell + widgets (`Card`, `DashboardLayout`, `DashboardIcons`) reused from
Sprints 3–5; recruiter nav comes from `recruiterChrome.js`.

## Responsive strategy
Desktop: fixed sidebar + multi-column detail (8/4 grid); job cards are horizontal
rows. Mobile (`<lg`): sticky top bar + bottom tab bar, full-width "+ New Job",
horizontally scrollable status pills, stacked cards, single-column detail/form.
One responsive React build reproduces both Stitch device designs.

## React mapping
Material-Symbols icons → inline SVG (`DashboardIcons`); Stitch primary/tertiary →
`bg-brand`/`text-accent` tokens; status badge colors → `STATUS_BADGE` map in
`utils/jobFormat.js`; the skills tag input → comma-separated field parsed to a
JSON list. Applicants counts shown in the Stitch detail are placeholders until
Sprint 7 (Applications).

## Stitch — Job Offer management (upgrade)

Grounded in the approved XQuesty design system (`assets/12818573245432219414`,
violet #6d28d9 / emerald #059669 / Inter). The upgrade reuses that system and the
recruiter dashboard shell; new affordances were designed against it:

- **Job Offers list**: status pills (incl. `archived`), an applicants count chip,
  and a per-card action row (View, Copy link, Edit, Disable/Enable, Archive).
- **Job Details**: a "Public application link" card (copy + regenerate) and an
  inline applicants panel.

Prompt used to frame the layout: *"Recruiter job offers list and job detail with a
shareable public-link card (copy + regenerate), status pills, applicant count, and
per-job manage actions; violet/emerald SaaS, Inter, rounded cards, pill buttons."*

React mapping: `JobOffers.jsx`, `JobOfferDetails.jsx`, `JobPublicLinkCard.jsx`.

![Recruiter job offers list](screenshots/01-recruiter-job-offers-list.png)
![Job offer form](screenshots/02-job-offer-form.png)
![Job offer details](screenshots/03-job-offer-details.png)
![Copy public link](screenshots/04-copy-public-link.png)
![Disable / archive a job](screenshots/05-job-offer-disable-archive.png)
