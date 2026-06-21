# Sprint 9 — Folder Structure (AI Matching Engine)

## Backend
```
backend/app/
├── main.py                          EDIT  include matching router
├── models/__init__.py               EDIT  import MatchingScore
├── models/matching.py               NEW   MatchingScore ORM (+ job/candidate rels)
├── schemas/matching.py              NEW   MatchingScoreOut (nested job + candidate_email)
├── services/matching_service.py     NEW   rule-based compute + recalc/list (ownership)
└── routers/matching.py              NEW   /matching endpoints
alembic/versions/d9905379876c_create_matching_scores_table.py   NEW
backend/check_matching_api.py        NEW   end-to-end test (stdlib)
```

## Frontend
```
frontend/src/
├── App.jsx                          EDIT  routes /jobs/:id/matching, /recommendations
├── pages/
│   ├── RecruiterMatching.jsx        NEW   ranked candidates + Recalculate
│   ├── CandidateRecommendations.jsx NEW   ranked jobs
│   ├── JobOfferDetails.jsx          EDIT  "AI Matches" button
│   └── CandidateDashboard.jsx       EDIT  jobs -> /recommendations
├── components/matching/MatchingScoreCard.jsx   NEW  score ring + sub-bars + explanation
├── components/dashboard/candidateChrome.js     EDIT  jobs -> /recommendations
└── services/matchingApi.js          NEW   matching API client
```

## MVC at a glance
| Layer | Backend | Frontend |
|-------|---------|----------|
| Model | `models/matching.py`, `schemas/matching.py`, migration | `services/matchingApi.js` |
| View | — | `RecruiterMatching.jsx`, `CandidateRecommendations.jsx`, `MatchingScoreCard.jsx` |
| Controller | `routers/matching.py`, `services/matching_service.py`, `deps.py`, `main.py` | `App.jsx` routes, recalc/nav handlers |
