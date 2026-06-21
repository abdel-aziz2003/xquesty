# Sprint 18 — MVC Mapping

How the performance work maps onto XQuesty’s Model–View–Controller layers.
No new tables or features were added — existing layers were optimized in place.

## Backend

### Model (data structures / persistence)
| File | Change |
|---|---|
| `backend/alembic/versions/f1a2b3c4d5e6_sprint18_perf_indexes.py` | **New migration** — B-tree indexes on the list filter/sort columns (`users.role`, `users.created_at`, `job_offers.status/created_at`, `applications.status/created_at`, `company_profiles.created_at`, `matching_scores.score/created_at`). |
| `app/models/*.py` | Unchanged — FK columns were already indexed; relationships unchanged. The fix is *how* we load them, not their definition. |

### Controller (services + routers)
| File | Role | Change |
|---|---|---|
| `app/services/admin_user_service.py` | Service | Eager-load 3 profiles via `selectinload`; SQL `LIKE` search across email + profile names; `limit`/`offset`; returns `(rows, total)`. |
| `app/services/admin_application_service.py` | Service | `joinedload` candidate→candidate_profile; `IN`-subquery search (avoids JSON `DISTINCT`); page-scoped company map; pagination. |
| `app/services/admin_matching_service.py` | Service | `joinedload` candidate→candidate_profile; page-scoped job/company maps; pagination. |
| `app/services/admin_company_service.py` | Service | Eager-load owner profiles; SQL search; page-scoped job/applicant-count lookups; pagination. Sub-lists use `joinedload`. |
| `app/services/admin_job_service.py` | Service | Page-scoped company/recruiter/count maps; eager-load recruiter profiles; `IN`-subquery search; pagination. |
| `app/services/admin_common.py` | Service helper | **New `candidate_name()`** — candidate-profile-only name resolver that never triggers fall-through lazy loads. |
| `app/routers/admin_users.py` · `admin_applications.py` · `admin_matching.py` · `admin_companies.py` · `admin_jobs.py` | Controller | Add `limit`/`offset` query params (`ge=1, le=200`); set `X-Total-Count` header; still return a JSON list (unchanged response model). |
| `app/main.py` | Controller (composition root) | CORS `expose_headers=["X-Total-Count"]` so the browser can read the pager total. |

## Frontend

### View (presentational components)
| File | Role | Change |
|---|---|---|
| `src/components/ui/DataStates.jsx` | **New** View | `ListSkeleton`, `EmptyState`, `ErrorState` (Retry + timeout copy), `Pagination`. Reusable async-state primitives. |
| `src/components/RouteFallback.jsx` | **New** View | Lightweight Suspense fallback for lazy route chunks. |
| `src/pages/admin/AdminUsersPage.jsx` | View + inline Controller | Skeleton/empty/error states, pagination UI, debounced search, page-1 reset, memoized rows (`UserRow` + `useMemo`). |

### Controller (routing + API clients)
| File | Role | Change |
|---|---|---|
| `src/App.jsx` | Controller (routing) | Every page `React.lazy`-loaded behind one `<Suspense>` → per-route code splitting. |
| `src/services/authApi.js` | Model/Controller (API client) | 20 s axios `timeout`; flag aborted requests `isTimeout` so Views can show timeout-specific errors. |
| `src/services/adminUsersApi.js` | Model (API client) | `listUsers` passes `limit`/`offset`, returns `{ rows, total }` from `X-Total-Count`. |

## Tests
| File | Change |
|---|---|
| `backend/check_perf.py` | **New** — 29 checks: latency budget, `X-Total-Count`, `limit`/`offset` behaviour, limit clamp, fast search. |
| `backend/check_admin_cc_api.py` | Unchanged, still 47/47 — proves the optimization is backwards-compatible. |
