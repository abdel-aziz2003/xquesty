# MVC Chapter — Sprint 9: AI Matching Engine

## Overview
| Layer | Files |
|-------|-------|
| **Model** | `models/matching.py`, `schemas/matching.py`, migration `d9905379876c` — frontend `services/matchingApi.js` |
| **View** | `pages/RecruiterMatching.jsx`, `pages/CandidateRecommendations.jsx`, `components/matching/MatchingScoreCard.jsx` |
| **Controller** | `routers/matching.py`, `services/matching_service.py`, `core/deps.py`, `main.py` — frontend `App.jsx` routes, recalc/nav handlers |

---

## Model
### `backend/app/models/matching.py` (NEW)
ORM for `matching_scores`; UNIQUE (candidate_id, job_offer_id); job/candidate
relationships for nesting.
![Model — matching model](screenshots/13-mvc-model-matching-model-code.png)

### `backend/app/schemas/matching.py` (NEW)
MatchingScoreOut (overall + 3 sub-scores + explanation + nested job + candidate_email).
![Model — matching schemas](screenshots/14-mvc-model-matching-schemas-code.png)

### migration `d9905379876c` (NEW)
![Model — migration](screenshots/15-mvc-model-matching-migration-code.png)

### `frontend/src/services/matchingApi.js` (NEW)
recalcForJob / listForJob / listForCandidate.
![Model — matchingApi](screenshots/17-mvc-model-matchingapi-code.png)

---

## View
### `frontend/src/pages/RecruiterMatching.jsx` (NEW)
Ranked candidate matches + Recalculate (recruiter).
![View — recruiter matching](screenshots/19-mvc-view-recruiter-matching-code.png)
![Stitch — recruiter matching](screenshots/09-stitch-recruiter-matching-desktop.png)

### `frontend/src/pages/CandidateRecommendations.jsx` (NEW)
Ranked job recommendations (candidate).
![View — recommendations](screenshots/18-mvc-view-recommendations-code.png)
![Stitch — recommendations](screenshots/10-stitch-candidate-recommendations-desktop.png)

### `components/matching/MatchingScoreCard.jsx` (NEW)
Shared score ring + sub-bars + explanation; `variant` switches role context.

---

## Controller
### `backend/app/services/matching_service.py` (NEW) — the engine
`compute_scores` (pure rule-based), `_upsert`, `recalc_for_job` (ownership + loop
applicants), `list_for_job`, `list_for_candidate`.
![Controller — matching service](screenshots/16-mvc-controller-matching-service-code.png)

### `backend/app/routers/matching.py` (NEW)
recalc / job-scores / candidate-me with role guards.
![Controller — matching router](screenshots/20-mvc-controller-matching-router-code.png)

---

## MVC Flow
![MVC flow — Matching](screenshots/08-matching-mvc-flow.png)
