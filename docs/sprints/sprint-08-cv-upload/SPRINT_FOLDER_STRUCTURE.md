# Sprint 8 — Folder Structure (CV Upload & Parsing)

## Backend
```
backend/app/
├── main.py                       EDIT  include cvs router + mount /files StaticFiles
├── models/__init__.py            EDIT  import CV
├── models/cv.py                  NEW   CV ORM (cvs table)
├── schemas/cv.py                 NEW   CVOut
├── services/cv_parser.py         NEW   extract_text / parse_skills / parse_experience (placeholder)
├── services/cv_service.py        NEW   validate + save file + parse + persist; list; delete
└── routers/cv.py                 NEW   POST /cvs/upload, GET /cvs/me, DELETE /cvs/{id}
alembic/versions/4abf7c465094_create_cvs_table.py   NEW
backend/uploads/cvs/              NEW   local file storage (served at /files)
backend/check_cvs_api.py          NEW   end-to-end test (multipart, stdlib)
```

## Frontend
```
frontend/src/
├── App.jsx                       EDIT  route /cv
├── pages/
│   ├── CVUpload.jsx              NEW   CV / Documents page
│   └── CandidateDashboard.jsx    EDIT  "Upload CV" -> /cv
├── components/cv/
│   ├── CVPreviewCard.jsx         NEW   uploaded-CV row
│   └── CVParsedInfoSection.jsx   NEW   parsed skills + experience
├── components/dashboard/candidateChrome.js   EDIT  add cv -> /cv route
└── services/cvApi.js             NEW   CV API client (FormData upload)
```

## MVC at a glance
| Layer | Backend | Frontend |
|-------|---------|----------|
| Model | `models/cv.py`, `schemas/cv.py`, migration | `services/cvApi.js` |
| View | — | `CVUpload.jsx`, `CVPreviewCard.jsx`, `CVParsedInfoSection.jsx` |
| Controller | `routers/cv.py`, `services/cv_service.py`, `services/cv_parser.py`, `deps.py`, `main.py` | `App.jsx` route, candidateChrome, upload/delete handlers |
