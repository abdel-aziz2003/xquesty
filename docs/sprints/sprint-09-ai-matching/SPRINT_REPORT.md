# Sprint 9 — Report (AI Matching Engine)

> **Outcome:** A transparent rule-based engine scores candidates against jobs from
> their CV skills/experience. Recruiters recompute and review ranked candidates;
> candidates get ranked recommendations. **16/16 API tests pass; build clean.**

## 1. What shipped
| Capability | How |
|------------|-----|
| Recompute matches | `POST /matching/recalculate/job/{id}` (scores all applicants) |
| Review ranked candidates | `GET /matching/job/{id}` (recruiter) |
| Recommendations | `GET /matching/candidate/me` (candidate) |
| Score breakdown | overall + skills/experience/education sub-scores + explanation |

## 2. Database
`matching_scores` (UNIQUE candidate+job), migration `d9905379876c`.
![matching_scores table](screenshots/01-matching-table.png)

## 3. Scoring (rule-based)
`score = 0.6·skills + 0.25·experience + 0.15·education`. Verified example: a CV with
Python/FastAPI/PostgreSQL/Docker against a job requiring those 4 →
`skills_score=100`, `experience_score=25` (1 CV experience entry), `education=60`
→ **overall 75.2**. Engine lives in `services/matching_service.compute_scores`
(pure, swappable for ML later).
![Matching API](screenshots/02-matching-api.png)

## 4. Backend & frontend
Backend: `models/matching.py`, `schemas/matching.py`, `services/matching_service.py`,
`routers/matching.py`. Frontend: `RecruiterMatching.jsx`,
`CandidateRecommendations.jsx`, `MatchingScoreCard.jsx`, `matchingApi.js`.
![Stitch — recruiter matching](screenshots/09-stitch-recruiter-matching-desktop.png)
![Stitch — recommendations mobile](screenshots/11-stitch-candidate-recommendations-mobile.png)

## 5. Testing
`backend/check_matching_api.py` — **16/16 passed**: full chain company→job→CV→
apply→recalc; auth (candidate recalc 403, unknown job 404); skills_score=100;
overall>0 (75.2); candidate_email + explanation; recruiter read; candidate
recommendations with nested job. `npm run build` clean.

## 6. MVC flow
![MVC flow](screenshots/08-matching-mvc-flow.png)

## 7. Problems & fixes
- **Whose scores to compute?** Chose the job's **applicants** (bounded, meaningful
  for recruiters) rather than all candidates. Upsert keeps one row per pair.
- **No education data.** `education_score` is a neutral 60 placeholder until an
  education field exists; documented so the weighting stays honest.

## 8. Verification checklist
- [x] `matching_scores` table + migration (UNIQUE candidate+job)
- [x] rule-based scoring with sub-scores + explanation
- [x] recalc/read endpoints with role + ownership guards
- [x] recruiter + candidate matching pages wired in (AI Matches button, Recommended nav)
- [x] 16/16 API tests; frontend build clean
- [x] docs + Stitch + MVC + screenshots + PDF

## 9. Notes / deferred
- Real ML matching can replace `compute_scores` without API/schema changes.
- `education_score` becomes real when candidate education is captured.
