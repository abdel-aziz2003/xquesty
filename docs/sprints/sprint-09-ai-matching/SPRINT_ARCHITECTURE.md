# Sprint 9 — Architecture (AI Matching Engine)

> **Goal:** Match candidates to jobs with a transparent, rule-based engine.
> Adds the `matching_scores` table, a scoring service, and `/matching` endpoints,
> plus recruiter (ranked candidates) and candidate (recommendations) pages.

**Builds on:** Sprint 6 (job `required_skills`), Sprint 7 (applications →
who to score), Sprint 8 (CV `parsed_skills`/`parsed_experience` → candidate data).

## 1. Database — `matching_scores`
| Column | Type | Notes |
|--------|------|-------|
| `id` | UUID | PK |
| `candidate_id` | Integer | FK→users.id, CASCADE, indexed |
| `job_offer_id` | UUID | FK→job_offers.id, CASCADE, indexed |
| `score` | Float | overall 0–100 |
| `skills_score` / `experience_score` / `education_score` | Float | sub-scores |
| `explanation` | Text | human-readable reason |
| `created_at`/`updated_at` | DateTime(tz) | audit |

**UNIQUE (candidate_id, job_offer_id)** — one score per pair (recalc upserts).
Migration `d9905379876c`.

![matching_scores table](screenshots/01-matching-table.png)

## 2. Scoring algorithm (rule-based)
```
skills_score     = matched(required ∩ candidate_skills) / |required| * 100
experience_score = min(#cv.parsed_experience * 25, 100)
education_score  = 60                      # neutral placeholder (no education data)
score            = 0.60*skills + 0.25*experience + 0.15*education
explanation      = "Matched N/M required skills: ..."
```
Candidate skills/experience come from the candidate's **latest CV** (Sprint 8).
Deterministic and explainable; a real ML model can later replace
`compute_scores` without changing the API or schema.

## 3. Backend layered design
```
routers/matching.py -> services/matching_service.py (compute + upsert + ownership)
   reads models: CV (skills), JobOffer (required_skills), Application (who applied)
   writes model: MatchingScore ; shaped by schemas/matching.py (nested job + candidate_email)
   guarded by core/deps.py (recruiter / candidate roles)
```

## 4. API endpoints
![Matching API](screenshots/02-matching-api.png)

| Method | Path | Role | Returns |
|--------|------|------|---------|
| POST | `/matching/recalculate/job/{job_id}` | recruiter | `200 [MatchingScoreOut]` · `403`/`404` |
| GET | `/matching/job/{job_id}` | recruiter | `200` ranked desc · `403`/`404` |
| GET | `/matching/candidate/me` | candidate | `200` ranked desc |

Recalculation scores every applicant of the job; recruiter reads owned-job
scores; candidate reads their own (with nested job for the recommendation card).

## 5. Frontend
```
/jobs/:id/matching   RecruiterMatching         (ranked candidates + Recalculate)
/recommendations     CandidateRecommendations  (ranked jobs + View/Apply)
components/matching/MatchingScoreCard.jsx       (score ring + sub-bars + explanation)
services/matchingApi.js                          recalcForJob / listForJob / listForCandidate
```
Job details gains an **AI Matches** button; the candidate **Recommended Jobs** nav
and dashboard route to `/recommendations`.

## 6. Security
Recalc/job-scores require the **recruiter** role + job ownership (403 otherwise);
candidate recommendations require the **candidate** role. Identity from the token.

## 7. Exit criteria
- [x] `matching_scores` table + migration (UNIQUE candidate+job)
- [x] rule-based scoring with sub-scores + explanation
- [x] recalc/read endpoints with role + ownership guards
- [x] recruiter + candidate matching pages
- [x] 16/16 API tests; frontend builds clean
- [x] docs + Stitch + MVC + screenshots + PDF
