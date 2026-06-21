# Sprint 3 — Candidate Module (index)

Sprint 3 lets a **candidate create and manage a professional profile**. It adds
the first *role-specific* feature on top of the Sprint 2 authentication system:
a `candidate_profiles` table (one-to-one with a `users` row), a full CRUD API
under `/candidate/profile`, and a React profile page reachable from the
dashboard.

> **Status: STEP 1 (architecture) — documentation first, no code yet.**
> Per the agreed workflow, this sprint is *designed and documented before any
> code is written*. The documents below are the plan; implementation starts only
> after they are approved.

By the end of Sprint 3 a candidate will be able to:
**view**, **create**, **edit**, **save**, **upload information into**, and
**complete** their profile.

## Documents
- [`SPRINT_ARCHITECTURE.md`](SPRINT_ARCHITECTURE.md) — the design: candidate
  architecture, database, API, frontend, decisions
- [`SPRINT_FOLDER_STRUCTURE.md`](SPRINT_FOLDER_STRUCTURE.md) — every file this
  sprint adds/changes, on backend and frontend
- [`SPRINT_IMPLEMENTATION_PLAN.md`](SPRINT_IMPLEMENTATION_PLAN.md) — the ordered,
  step-by-step build (matches STEP 2 … STEP 9)
- [`STITCH_DESIGN.md`](STITCH_DESIGN.md) — **Stitch MCP design chapter** for the
  professional **Candidate Dashboard** (Stitch-first redesign of the placeholder
  dashboard): prompt, generated desktop/mobile designs, component hierarchy,
  responsive strategy, and how the React maps to the design
- [`MVC_MAPPING.md`](MVC_MAPPING.md) — **Model–View–Controller breakdown** of the
  candidate module: every planned file classified as Model, View, or Controller,
  with the reason, purpose, key code, and the end-to-end MVC flow
- `SPRINT_REPORT.md` — *(created after implementation)* the final report:
  files, endpoints, validation, testing, problems & fixes, verification
- `sprint-03-candidate-module.pdf` — *(generated at STEP 9)* the compiled
  course-style PDF, including the MVC and Database chapters

## How this maps to the requested steps
| Step | What it covers | Where |
|------|----------------|-------|
| STEP 1 | Architecture (this folder's docs) | all five `.md` files here |
| STEP 2 | Database design + migration | `SPRINT_ARCHITECTURE.md` §3, plan Phase A |
| STEP 3 | Backend MVC (model, schemas, service, router) | `MVC_MAPPING.md`, plan Phase B |
| STEP 4 | Frontend MVC (page, form, service) | `MVC_MAPPING.md`, plan Phase C |
| STEP 5 | Dashboard integration + routing | `SPRINT_ARCHITECTURE.md` §6, plan Phase C |
| STEP 6 | Validation | `SPRINT_ARCHITECTURE.md` §7 |
| STEP 7 | Testing | `SPRINT_IMPLEMENTATION_PLAN.md` Phase D |
| STEP 8 | Screenshots | `SPRINT_IMPLEMENTATION_PLAN.md` "Screenshots planned" |
| STEP 9 | PDF | `SPRINT_IMPLEMENTATION_PLAN.md` Phase E |

## Rebuild (after implementation)
```
# from project root, with backend venv + frontend dev server running:
backend\.venv\Scripts\python.exe docs\tools\capture_code_screenshots.py        # MVC code shots
backend\.venv\Scripts\python.exe docs\tools\capture_screenshots_sprint03.py    # UI/API shots (added at STEP 8)
backend\.venv\Scripts\python.exe docs\tools\build_pdf.py 3                      # -> sprint-03-candidate-module.pdf
```
