# Sprint 18 — Performance Optimization · Report

**Status:** ✅ Complete · **Theme:** make XQuesty fast everywhere, no new features.

## What we set out to do
Fix the app-wide slowness — starting with the Admin Users page, which never
finished loading — across backend queries, frontend loading, and UX states.

## Method (measure → fix highest-impact → verify)
1. **Measured** each admin endpoint with a live SQL-query counter against the
   real Supabase database before touching code.
2. **Fixed** the dominant cost first (the N+1), then pagination, search, indexes.
3. **Re-measured** after every change.
4. **Added tests** and re-ran the existing suite to prove no regression.
5. **Regenerated** docs + PDF.

## Backend — what changed
- **Eliminated N+1** in all five admin list services with `selectinload` /
  `joinedload`, plus a `candidate_name()` helper that avoids fall-through lazy
  loads. Query counts dropped from `1 + 3N` to a **constant 3–9**.
- **Pagination** on every list endpoint: `?limit` (default 50, max 200) +
  `?offset`, with the total in the **`X-Total-Count`** header. Response models
  stayed plain lists, so nothing downstream broke.
- **Search/filter pushed into SQL** (`LIKE`, and `IN`-subqueries where a JOIN
  over the JSON `required_skills` column would break `DISTINCT`).
- **Page-scoped lookups** replaced two full-table scans (jobs + companies) in
  the applications and matching services.
- **Indexes** migration on the hot filter/sort columns.
- **CORS** `expose_headers` so the browser can read the pagination total.

## Frontend — what changed
- **20 s axios timeout** — the core fix for infinite “Loading…”; hung requests
  now reject and surface an error state.
- **Route-level code splitting** with `React.lazy`/`Suspense` — each page is its
  own chunk; a logged-out visitor no longer downloads the admin control center.
- **Reusable async states** (`ListSkeleton`, `EmptyState`, `ErrorState` with
  Retry, `Pagination`) and applied them to the Admin Users page.
- **Debounced search** (250 ms), **page-1 reset** on filter/search change,
  **memoized rows** to avoid needless re-renders.

## Measured results

### Backend latency & query count (live DB)
| Endpoint | Before | After | Queries before → after |
|---|---:|---:|---:|
| `/admin/users` (205 rows) | 39,356 ms | **481 ms** | 604 → **5** |
| `/admin/companies` (69) | 12,300 ms | **479 ms** | 204 → **8** |
| `/admin/jobs` (50) | 8,811 ms | **594 ms** | 148 → **9** |
| `/admin/applications` (47) | 7,705 ms | **259 ms** | 109 → **3** |
| `/admin/matching-records` (8) | 1,458 ms | **251 ms** | 25 → **4** |

The Admin Users page went from **~39 s (effectively a hang) to well under one
second**, and the query count is now independent of how many rows exist.

### Frontend bundle
The single application bundle was split into ~40 on-demand chunks. Initial load
now ships the vendor bundle + the landing page only; the Admin Users chunk
(~11.5 kB / 3.4 kB gzip) and every other page load lazily on navigation.

## Tests
| Suite | Result |
|---|---|
| `backend/check_perf.py` (new) | **29 / 29 passed** — latency budget, `X-Total-Count`, `limit`/`offset`, limit clamp, fast search. |
| `backend/check_admin_cc_api.py` (existing) | **47 / 47 passed** — unchanged, proving backwards compatibility. |
| `frontend` `npm run lint` | clean |
| `frontend` `npm run build` | clean, code-split |

## How to reproduce
```bash
# 1. Start the API (from project root)
run-backend.bat                       # or: uvicorn app.main:app --port 8000

# 2. Apply the new indexes
backend\.venv\Scripts\python.exe -m alembic upgrade head

# 3. Seed the admin, then run both suites
backend\.venv\Scripts\python.exe backend\seed_admin.py
backend\.venv\Scripts\python.exe backend\check_admin_cc_api.py http://127.0.0.1:8000
backend\.venv\Scripts\python.exe backend\check_perf.py        http://127.0.0.1:8000

# 4. Frontend
cd frontend && npm run lint && npm run build

# 5. Rebuild this PDF
python docs/tools/build_pdf.py 18
```

## Follow-ups (not blocking)
- Wire the reusable `Pagination`/`ListSkeleton`/`ErrorState` into the remaining
  admin list pages (jobs, companies, applications, matching) — the backend
  already paginates them; only the pager UI is pending (capped at 200 today).
- Consider server-side caching for `/admin/matching-records` aggregates if the
  matching table grows large.

![Admin Users — skeleton loading state](screenshots/01-admin-users-skeleton.png)
![Admin Users — retryable error state](screenshots/03-admin-users-error.png)
