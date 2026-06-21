# Stitch MCP Design — Sprint 9: AI Matching

Designed in Google Stitch first. Project `projects/10981221022030183173`, design
system `assets/12818573245432219414` (XQuesty Brand).

## Screens generated
| Screen | Device | Stitch id |
|--------|--------|-----------|
| AI Matching (recruiter) | Desktop | `c9366179b97d4953a4f04efbedb25a98` |
| Recommended for you (candidate) | Desktop | `084405dd06314bfa9e041e54c0d17c79` |
| Recommended for you (candidate) | Mobile | `3c6f5cc1f8ac4f84ac9860a4cca45bb9` |

## Prompts (summary)
- **Recruiter matching:** breadcrumb; "AI Matches for <job>" + "Recalculate
  matches"; ranked candidate cards with a big match-score ring, three sub-score
  bars (Skills/Experience/Education), an AI explanation line, matched-skill pills,
  View profile; top card has an emerald "Top match" ribbon.
- **Candidate recommendations:** ranked job cards with overall % + ring, sub-score
  chips, matched-skill pills, salary, View/Apply; top card "Best match" accent.

## Generated designs
![AI Matching — Recruiter (Stitch)](screenshots/09-stitch-recruiter-matching-desktop.png)
![Recommended — Candidate Desktop (Stitch)](screenshots/10-stitch-candidate-recommendations-desktop.png)
![Recommended — Candidate Mobile (Stitch)](screenshots/11-stitch-candidate-recommendations-mobile.png)

## Component hierarchy
```
RecruiterMatching (VIEW) -> DashboardLayout(recruiter,"postings") + Recalculate + MatchingScoreCard[variant=recruiter]
CandidateRecommendations (VIEW) -> DashboardLayout(candidate,"jobs") + MatchingScoreCard[variant=candidate]
MatchingScoreCard -> ProgressRing(score) + 3 SubBars + explanation + (recruiter: email | candidate: job + View/Apply)
```

## Responsive strategy
Both pages: desktop sidebar + stacked ranked cards; mobile top bar + bottom tab
bar + single-column cards (the score ring sits left of the details, sub-bars wrap
to one column). One responsive `MatchingScoreCard` serves both roles via a
`variant` prop.

## React mapping
The overall score → shared `ProgressRing`; sub-scores → thin `SubBar`s; the
backend `explanation` string is shown verbatim; matched skills come from the
job's `required_skills` intersected with CV skills (computed server-side). The
"Recalculate matches" button calls `POST /matching/recalculate/job/{id}`.
