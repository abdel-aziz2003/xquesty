# Sprint 9 — AI Matching Engine (index)

Rule-based matching between candidates and job offers, scored from the CV skills
(Sprint 8) against each job's required_skills (Sprint 6). Recruiters recompute and
review ranked candidates; candidates see ranked recommendations.

> **Rule-based by design** (not ML): `score = 0.6·skills + 0.25·experience +
> 0.15·education`. A clean, explainable baseline to build on later.

## Documents
- `SPRINT_ARCHITECTURE.md` · `SPRINT_FOLDER_STRUCTURE.md` · `SPRINT_IMPLEMENTATION_PLAN.md`
- `STITCH_DESIGN.md` (recruiter matching + candidate recommendations) · `MVC_MAPPING.md` · `SPRINT_REPORT.md`
- `sprint-09-ai-matching.pdf`

## Fields (`matching_scores`)
`id` (UUID), `candidate_id` (FK→users), `job_offer_id` (FK→job_offers),
`score`, `skills_score`, `experience_score`, `education_score`, `explanation`,
`created_at`, `updated_at`. UNIQUE (candidate_id, job_offer_id).

## Endpoints
- `POST /matching/recalculate/job/{job_id}` (recruiter, owns job)
- `GET /matching/job/{job_id}` (recruiter, owns job)
- `GET /matching/candidate/me` (candidate)

## Scoring
`skills_score` = matched required-skills / total required-skills × 100 (candidate
skills from latest CV); `experience_score` = min(#CV-experience × 25, 100);
`education_score` = 60 (placeholder). Recalculation scores every **applicant** of
the job and upserts one row per (candidate, job).

## Rebuild
```
backend\.venv\Scripts\python.exe docs\tools\capture_code_screenshots.py
backend\.venv\Scripts\python.exe docs\tools\capture_db_tables.py
backend\.venv\Scripts\python.exe docs\tools\build_pdf.py 9
```
