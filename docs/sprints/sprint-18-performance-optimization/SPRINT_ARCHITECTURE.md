# Sprint 18 — Performance Optimization · Architecture

> **Goal:** make XQuesty fast everywhere. No new features this sprint — only
> performance, and the UX states (skeleton / empty / error) that keep the app
> from ever hanging on “Loading…”.

## 1. The trigger: the Admin Users page hung forever

The Admin Users page never finished loading. Measuring the backend service
directly (with a SQLAlchemy `before_cursor_execute` counter) exposed why:

| Endpoint (before) | Rows | Time | SQL queries |
|---|---:|---:|---:|
| `GET /admin/users` | 205 | **39,356 ms** | **604** |
| `GET /admin/companies` | 69 | 12,300 ms | 204 |
| `GET /admin/jobs` | 50 | 8,811 ms | 148 |
| `GET /admin/applications` | 47 | 7,705 ms | 109 |
| `GET /admin/matching-records` | 8 | 1,458 ms | 25 |

604 queries for 205 users is the classic **N+1** signature: `1 + 3N`.

## 2. Root cause

### 2.1 N+1 via lazy-loaded profiles
Every admin list built its rows through `user_summary()` / `display_name()`,
which read `user.candidate_profile`, `user.recruiter_profile` **and**
`user.admin_profile`. Those relationships are lazy, so **each row fired up to
three extra `SELECT`s**. Against the remote Supabase pooler (~50–60 ms/round
trip) that is seconds of latency per page.

### 2.2 No pagination
Services ended in `.all()` — the whole table was serialized into one response.
Response size and query cost grew without bound as data grew.

### 2.3 Search done in Python
`?q=` filtered the **already-fully-loaded** list in Python, so the worst case
(load everything, then throw most of it away) ran on every search keystroke.

### 2.4 Whole-table helper maps
`admin_application_service` and `admin_matching_service` did
`db.query(JobOffer).all()` **and** `db.query(CompanyProfile).all()` to build
lookup dicts — two full-table scans regardless of how many rows the page showed.

### 2.5 Frontend had no timeout
`axios.create({ baseURL })` set **no `timeout`**. A slow/hung request never
rejected, so pages with `.catch(() => setState("error"))` could spin forever —
the 39 s query rendered as an infinite “Loading…”.

## 3. Backend fix strategy

```
                 BEFORE                              AFTER
  query.all()  ──►  for row: row.profile      query
                       (lazy SELECT ×3N)         .options(selectinload/joinedload(...))   ← eager, constant
  python filter(q)                               .filter(SQL search)                       ← pushed to DB
  (no limit)                                      .offset(off).limit(lim)                   ← bounded page
                                                  + X-Total-Count header                    ← pager metadata
```

1. **Eager loading.** Replace per-row lazy loads with explicit loader options:
   * `selectinload` for the three one-to-one profiles when we query `User`
     directly (users list, company owners, job recruiters) — a constant ~3
     extra `IN (...)` queries no matter the row count.
   * `joinedload` chains (`joinedload(Application.candidate).joinedload(User.candidate_profile)`)
     where the parent relationship is already `lazy="joined"` (applications,
     matching) — the profile rides along in the same JOIN, **zero** extra queries.
   * A new `candidate_name()` helper reads **only** `candidate_profile` (never
     falling through to the recruiter/admin profiles), so eager-loading one
     profile is enough — `display_name()` would have re-introduced N+1 for any
     applicant whose candidate profile was null.

2. **Pagination.** Every list service takes `limit` (default 50, hard max 200)
   and `offset`, returns `(rows, total)`. Routers set the **`X-Total-Count`**
   response header and still return a plain JSON list — so the API shape is
   unchanged and every existing client keeps working.

3. **Search in SQL.** `?q=` is now `LIKE` across the relevant columns. Where a
   join over the JSON `required_skills` column would break `DISTINCT`
   (Postgres can’t compare `json`), search resolves through `IN (subquery)`
   instead of joins — no row duplication, no `DISTINCT`.

4. **Page-scoped lookups.** Company/recruiter/count maps are built only for the
   ids on the current page (`... .filter(Model.id.in_(page_ids))`), never the
   whole table.

5. **Indexes** (`f1a2b3c4d5e6_sprint18_perf_indexes`). B-tree indexes on the
   columns the lists filter/sort by: `users.role`, `users.created_at`,
   `job_offers.status/created_at`, `applications.status/created_at`,
   `company_profiles.created_at`, `matching_scores.score/created_at`.
   Foreign-key columns were already indexed by their models.

## 4. Frontend fix strategy

| Concern | Fix |
|---|---|
| Infinite “Loading…” | **20 s axios `timeout`** → hung requests reject; errors flagged `isTimeout`. |
| Bundle size | **`React.lazy` + `Suspense`** for every route — admin code is its own chunk a visitor never downloads. |
| “Loading…” text | **`<ListSkeleton>`** shimmer rows. |
| No empty state | **`<EmptyState>`** (search-aware copy). |
| No error state | **`<ErrorState>`** with **Retry** + timeout-aware message. |
| Pagination | **`<Pagination>`** Prev/Next driven by `X-Total-Count`. |
| Fast search | 250 ms **debounce**, server-side filter, **reset to page 1** on change. |
| Re-renders | Row extracted + **`useMemo`** so typing doesn’t rebuild every row. |

`X-Total-Count` is read in the browser via CORS `expose_headers=["X-Total-Count"]`.

## 5. Results

| Endpoint | Before | After | Speed-up |
|---|---:|---:|---:|
| `/admin/users` | 39,356 ms · 604 q | **481 ms · 5 q** | **~82×** |
| `/admin/companies` | 12,300 ms · 204 q | **479 ms · 8 q** | ~26× |
| `/admin/jobs` | 8,811 ms · 148 q | **594 ms · 9 q** | ~15× |
| `/admin/applications` | 7,705 ms · 109 q | **259 ms · 3 q** | ~30× |
| `/admin/matching-records` | 1,458 ms · 25 q | **251 ms · 4 q** | ~6× |

Query counts are now **constant** (3–9) regardless of row count — the N+1 is
gone. `backend/check_perf.py` (29 checks) guards against regression, and the
existing `check_admin_cc_api.py` (47 checks) still passes unchanged, proving the
optimization is fully backwards-compatible.

![Admin Users page — skeleton loading state](screenshots/01-admin-users-skeleton.png)
![Admin Users page — loaded with pagination](screenshots/02-admin-users-paginated.png)
![Admin Users page — error/retry state](screenshots/03-admin-users-error.png)
