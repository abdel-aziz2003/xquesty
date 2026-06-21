# Sprint 17 — Advanced Admin Control Center (index)

A major upgrade of the admin area into a full control center: manage users,
candidates, recruiters, companies, jobs, applications, matching records, **admin
accounts**, the admin's **own profile**, and **API keys** — with a redesigned
sidebar, a profile dropdown, a dedicated **Settings** layout, and a real
**avatar upload** (file + drag-and-drop, not URLs).

> **Status: STEP 1 (architecture) + STEP 2 (Stitch design) — design first, no code.**
> Per the project rules this sprint is designed and the Stitch UI approved before
> implementation. Backend/frontend/migrations begin only after approval.

## Headline changes
- **Sidebar:** Dashboard · Users · Candidates · Recruiters · Companies · Jobs ·
  Applications · Matching Records · API Keys. **Settings removed** from the
  sidebar → moved to the **profile dropdown** (My Profile · Settings · Logout).
- **Settings layout** with its own secondary sidebar: My Profile · Admin Users ·
  API Keys · Security.
- **Admin users are separated** from normal Users (only in Settings → Admin Users).
- **Avatar system:** upload (file + drag/drop) + preview; gendered/role default
  fallbacks shipped as local assets (no URLs required).
- **API keys** (e.g. OpenAI) stored encrypted, shown masked (`sk-****abcd`),
  never returned in full.

## Documents
- [`SPRINT_ARCHITECTURE.md`](SPRINT_ARCHITECTURE.md) — DB, API, frontend, security
- [`SPRINT_FOLDER_STRUCTURE.md`](SPRINT_FOLDER_STRUCTURE.md) — files added/changed
- [`SPRINT_IMPLEMENTATION_PLAN.md`](SPRINT_IMPLEMENTATION_PLAN.md) — ordered build
- [`STITCH_DESIGN.md`](STITCH_DESIGN.md) — Stitch chapter (all admin screens)
- [`MVC_MAPPING.md`](MVC_MAPPING.md) — Model/View/Controller breakdown
- `SPRINT_REPORT.md` — *(after implementation)* tests + verification
- `sprint-17-advanced-admin-control-center.pdf` — *(generated at STEP 8)*

## Global docs updated this sprint
`docs/README.md`, `docs/architecture/PROJECT_ARCHITECTURE.md`,
`API_ARCHITECTURE.md`, `DATABASE_ARCHITECTURE.md`, `FOLDER_STRUCTURE.md`.
