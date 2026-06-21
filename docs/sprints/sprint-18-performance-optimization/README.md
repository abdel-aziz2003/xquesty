# Sprint 18 — Performance Optimization

> Make XQuesty fast everywhere. **No new features** — only performance and the
> loading/empty/error states that keep the UI from ever hanging.

## TL;DR
The Admin Users page hung on “Loading…” because `GET /admin/users` ran **604 SQL
queries in ~39 seconds** (a classic N+1) and the frontend had no request
timeout. We eliminated the N+1 with eager loading, paginated every admin list,
pushed search into SQL, added indexes, and gave the frontend a timeout plus
skeleton / empty / error / pagination states.

**Admin Users: 39,356 ms · 604 queries → 481 ms · 5 queries (~82× faster).**

## Contents
| File | What it covers |
|---|---|
| `SPRINT_ARCHITECTURE.md` | The diagnosis (N+1, no pagination, no timeout), the fix strategy, before/after metrics. |
| `MVC_MAPPING.md` | Every changed file mapped to Model / View / Controller. |
| `SPRINT_REPORT.md` | What changed, measured results, tests, how to reproduce. |
| `screenshots/` | UI captures (skeleton / paginated / error states, before-vs-after). |
| `sprint-18-performance-optimization.pdf` | The course-style PDF (regenerate with `python docs/tools/build_pdf.py 18`). |

## Key changes at a glance
**Backend** — eager loading (`selectinload`/`joinedload`) across the 5 admin
services, `limit`/`offset` + `X-Total-Count`, SQL search, page-scoped lookups,
an indexes migration.
**Frontend** — 20 s axios timeout, `React.lazy` route code-splitting, reusable
`DataStates` (skeleton/empty/error/pagination), debounced search, memoized rows.

## Tests
- `backend/check_perf.py` — **29/29** (latency, pagination, header, search).
- `backend/check_admin_cc_api.py` — **47/47** (unchanged → backwards-compatible).

## Capturing the screenshots
The `screenshots/` images referenced by the docs are captured from the running
app (start `run-backend.bat` + `run-frontend.bat`, log in as the seeded admin,
visit `/admin/users`). Until captured, the PDF renders labelled
`[SCREENSHOT PENDING]` placeholders for them.
