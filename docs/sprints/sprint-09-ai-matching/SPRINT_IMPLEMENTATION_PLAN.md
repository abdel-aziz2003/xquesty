# Sprint 9 — Implementation Plan (AI Matching Engine)

## Phase A — Database
1. `models/matching.py` — MatchingScore (candidate_id FK, job_offer_id FK, score +
   3 sub-scores, explanation; UNIQUE candidate+job; job/candidate relationships).
2. Register in `models/__init__.py`; migration `d9905379876c` → upgrade head.

## Phase B — Backend MVC
3. `services/matching_service.py` — `compute_scores` (pure), `_upsert`,
   `recalc_for_job` (ownership + loop applicants), `list_for_job`, `list_for_candidate`.
4. `schemas/matching.py` (MatchingScoreOut, nested job + candidate_email);
   `routers/matching.py` (recalc/job/candidate); mount in main.

## Phase C — Frontend MVC
5. `services/matchingApi.js`; `components/matching/MatchingScoreCard.jsx`.
6. `pages/RecruiterMatching.jsx`, `CandidateRecommendations.jsx`; routes +
   "AI Matches" on job details + candidate "Recommended Jobs" → /recommendations.

## Phase D — Testing
7. `backend/check_matching_api.py` — **16/16 passed**: full chain (company→job→CV→
   apply→recalc), auth (candidate recalc 403, unknown job 404), skills_score=100
   for 4/4 match, overall 75.2, candidate_email + explanation, recruiter read,
   candidate recommendations with nested job. `npm run build` clean.

## Phase E — Docs, screenshots, PDF
8. Stitch (recruiter matching desktop, candidate recommendations desktop+mobile).
9. `capture_code_screenshots.py`, `capture_db_tables.py`, `build_pdf.py 9`.

## Screenshots
01 table · 02 API · 08 flow · 09–11 Stitch · 13–20 MVC code.
