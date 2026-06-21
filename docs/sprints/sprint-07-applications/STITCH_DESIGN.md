# Stitch MCP Design — Sprint 7: Applications

Designed in Google Stitch first. Project `projects/10981221022030183173`, design
system `assets/12818573245432219414` (XQuesty Brand).

## Screens generated
| Screen | Device | Stitch id |
|--------|--------|-----------|
| My Applications (candidate) | Desktop | `474bd5ccfbb3422b81aa2c4c041d3924` |
| My Applications (candidate) | Mobile | `f210ac09f4df4fa099f9b792b3a60811` |
| Applicants (recruiter) | Desktop | `50d9c4966ed449c5917e2c943b96350d` |

## Prompts (summary)
- **My Applications:** candidate sidebar (My Applications active); header + status
  filter pills (All/Applied/Reviewing/Shortlisted/Rejected); application cards with
  job title, company · location, colored status badge (Applied=violet,
  Reviewing=gray, Shortlisted=emerald, Rejected=red), applied date, View job +
  Withdraw.
- **Applicants:** recruiter sidebar (Job Postings active); breadcrumb; header
  "Applicants for <job>" + count chip + status filters; applicant rows with avatar,
  name/headline, match % badge, status badge + control, applied date, View profile.

## Generated designs
![My Applications — Desktop (Stitch)](screenshots/09-stitch-candidate-apps-desktop.png)
![My Applications — Mobile (Stitch)](screenshots/10-stitch-candidate-apps-mobile.png)
![Applicants — Desktop (Stitch)](screenshots/11-stitch-recruiter-applicants-desktop.png)

## Component hierarchy
```
CandidateApplications (VIEW) -> DashboardLayout(candidate,"applications") + filters + Card[] (application rows)
ApplyJob (VIEW)              -> DashboardLayout(candidate) + job summary + Card(cover-letter form)
RecruiterApplications (VIEW) -> DashboardLayout(recruiter,"postings") + count + filters + Card(divided rows + status <select>)
```

## Responsive strategy
Candidate apps: desktop sidebar + stacked cards; mobile top bar + bottom tab bar
(Applications active) + horizontally scrollable status pills (Stitch mobile screen).
Recruiter applicants: desktop sidebar + divided row list; on mobile the rows wrap
to two lines (status control below). One responsive React build per page.

## React mapping
Status colors → `APP_STATUS_BADGE` map (`utils/applicationFormat.js`); the
recruiter status control is a `<select>` calling `PUT /applications/{id}/status`;
match % shown in the Stitch applicants design is a placeholder until Sprint 9
(AI matching). Candidate/recruiter nav from `candidateChrome`/`recruiterChrome`.

## Stitch — Applicants & candidate details (upgrade)

Reuses the approved design system. The applicants panel is a ranked list of
applicant cards: avatar, name/email, headline, location, applied-ago, a coloured
**match-score** pill, status badge, CV button, "View profile" and a status select.
The candidate-details page is a profile header + skills/experience + an
"Applications to your jobs" rail with per-job match scores.

Prompt used to frame the layout: *"Recruiter applicants list with match-score
pills and status controls, plus a candidate profile page (skills, experience, CV,
application history with match score); violet/emerald SaaS, Inter, rounded cards."*

React mapping: `ApplicantsList.jsx`, `ApplicantMatchCard.jsx`,
`RecruiterCandidateDetailsPage.jsx`.

![Job applicants list](screenshots/01-job-applicants-list.png)
![Applicant matching score](screenshots/02-applicant-matching-score.png)
![Candidate details for recruiter](screenshots/03-candidate-details-for-recruiter.png)
![Application status update](screenshots/04-application-status-update.png)
