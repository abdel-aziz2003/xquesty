# XQuesty — Documentation

This folder is the **source of truth** for how XQuesty is designed and built.
Everything here is written in Markdown; sprint PDFs are generated from these
Markdown files with `docs/tools/build_pdf.py`.

## How to navigate

### Architecture (read these first)
| Document | What it covers |
|----------|----------------|
| [architecture/PROJECT_ARCHITECTURE.md](architecture/PROJECT_ARCHITECTURE.md) | The big picture: tiers, layers, tech choices, roadmap |
| [architecture/DATABASE_ARCHITECTURE.md](architecture/DATABASE_ARCHITECTURE.md) | Supabase Postgres, SQLAlchemy, the two-URL pattern, planned schema |
| [architecture/API_ARCHITECTURE.md](architecture/API_ARCHITECTURE.md) | FastAPI, REST, request lifecycle, endpoints |
| [architecture/FOLDER_STRUCTURE.md](architecture/FOLDER_STRUCTURE.md) | Every folder and file, explained |
| [architecture/DEVELOPMENT_GUIDE.md](architecture/DEVELOPMENT_GUIDE.md) | How to set up and run the project on Windows |
| [architecture/STITCH_INTEGRATION.md](architecture/STITCH_INTEGRATION.md) | **Google Stitch (validated):** the timeout fix, proof of working generation, current assets, and the standing Stitch → React workflow |
| [architecture/STITCH_MCP_INTEGRATION.md](architecture/STITCH_MCP_INTEGRATION.md) | Original Stitch MCP investigation record: the two issues, the schema bug, verification & fallback |

### Sprints
Each sprint has its own **descriptively named** folder under [sprints/](sprints/)
containing:

```
sprint-XX-title/
├── SPRINT_ARCHITECTURE.md        what this sprint designs
├── SPRINT_FOLDER_STRUCTURE.md    files this sprint adds/changes
├── SPRINT_IMPLEMENTATION_PLAN.md the step-by-step build
├── MVC_MAPPING.md                Model-View-Controller breakdown of this sprint
├── SPRINT_REPORT.md              full report + file explanations + verification
├── screenshots/                  evidence images
└── sprint-XX-title.pdf           generated course-style PDF (with MVC chapter)
```

Current sprints:
- [sprints/sprint-00-architecture/](sprints/sprint-00-architecture/) — **Architecture & Project Setup**
- [sprints/sprint-01-landing-page/](sprints/sprint-01-landing-page/) — **Landing Page** (React + Tailwind v4)
- [sprints/sprint-02-authentication/](sprints/sprint-02-authentication/) — **Authentication** (JWT, login/register, protected routes)
- [sprints/sprint-03-candidate-module/](sprints/sprint-03-candidate-module/) — **Candidate Module** (candidate profile: create/edit/view)
- [sprints/sprint-04-recruiter-module/](sprints/sprint-04-recruiter-module/) — **Recruiter Module** (recruiter profile: create/edit/view)

> **MVC note.** XQuesty is documented around the **Model–View–Controller** pattern.
> Every sprint folder contains an `MVC_MAPPING.md` that classifies each file as
> Model, View, or Controller and explains why. The big-picture MVC story lives in
> [architecture/PROJECT_ARCHITECTURE.md](architecture/PROJECT_ARCHITECTURE.md#mvc-architecture).

## Regenerating a sprint PDF

```powershell
# From the project root, with the backend venv active (or any Python that has
# xhtml2pdf + markdown installed):
python docs/tools/build_pdf.py 0
# -> writes docs/sprints/sprint-00-architecture/sprint-00-architecture.pdf

python docs/tools/build_pdf.py all   # rebuilds every sprint PDF
```

## Documentation rules (for this project)
1. Docs are written **as we build**, never after.
2. Every created/edited/deleted file updates the relevant sprint docs.
3. The sprint PDF is regenerated whenever its Markdown changes.
4. Missing screenshots appear as `[SCREENSHOT PENDING]` placeholders until added.

## Sprint 17 — Advanced Admin Control Center
The admin area is now a full control center: manage users (non-admins only),
candidates, recruiters, companies, jobs, applications, matching records, **admin
accounts** (separate), the admin's **own profile** (avatar upload), and **API
keys** (encrypted + masked). Settings moved from the sidebar into a profile
dropdown + dedicated settings layout. New tables `admin_profiles`, `api_keys`
(migration `57d9ab212763`). See
[`sprints/sprint-17-advanced-admin-control-center/`](sprints/sprint-17-advanced-admin-control-center/).
