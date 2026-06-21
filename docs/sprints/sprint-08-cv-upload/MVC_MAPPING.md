# MVC Chapter — Sprint 8: CV Upload & Parsing

## Overview
| Layer | Files |
|-------|-------|
| **Model** | `models/cv.py`, `schemas/cv.py`, migration `4abf7c465094` — frontend `services/cvApi.js` |
| **View** | `pages/CVUpload.jsx`, `components/cv/CVPreviewCard.jsx`, `components/cv/CVParsedInfoSection.jsx` |
| **Controller** | `routers/cv.py`, `services/cv_service.py`, `services/cv_parser.py`, `core/deps.py`, `main.py` (router + StaticFiles) — frontend `App.jsx` route, upload/delete handlers |

---

## Model
### `backend/app/models/cv.py` (NEW)
ORM for `cvs`: candidate_id FK, file_url, original_filename, extracted_text,
parsed_skills/parsed_experience (JSON), created_at.
![Model — cv model](screenshots/13-mvc-model-cv-model-code.png)

### `backend/app/schemas/cv.py` (NEW)
`CVOut` response (no Create schema — upload is multipart).
![Model — cv schemas](screenshots/14-mvc-model-cv-schemas-code.png)

### migration `4abf7c465094` (NEW)
![Model — migration](screenshots/15-mvc-model-cv-migration-code.png)

### `frontend/src/services/cvApi.js` (NEW)
uploadCV (FormData) / listMyCVs / deleteCV / fileUrl.
![Model — cvApi](screenshots/17-mvc-model-cvapi-code.png)

---

## View
### `frontend/src/pages/CVUpload.jsx` (NEW)
Dropzone + Your CVs list + parsed-info panel.
![View — CV upload](screenshots/18-mvc-view-cvupload-code.png)
![Stitch — CV desktop](screenshots/09-stitch-cv-desktop.png)

### `components/cv/CVPreviewCard.jsx` + `CVParsedInfoSection.jsx` (NEW)
Presentational: one CV row (download/delete) and the skills+experience panel.

---

## Controller
### `backend/app/routers/cv.py` (NEW)
Async multipart upload + list + delete; candidate-only.
![Controller — cv router](screenshots/19-mvc-controller-cv-router-code.png)

### `backend/app/services/cv_service.py` (NEW)
Validate type/size, save file, run parser, persist; ownership on delete.
![Controller — cv service](screenshots/20-mvc-controller-cv-service-code.png)

### `backend/app/services/cv_parser.py` (NEW — placeholder)
extract_text / parse_skills / parse_experience (keyword + heuristic).
![Controller — cv parser](screenshots/16-mvc-controller-cv-parser-code.png)

---

## MVC Flow
![MVC flow — CV Upload](screenshots/08-cv-mvc-flow.png)
