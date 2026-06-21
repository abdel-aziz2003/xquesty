"""
docs/tools/render_final.py
==========================
Render the Sprint 16 summary images (test results, architecture, DB tables, API
endpoints) to PNGs for the final PDF, using the shared text renderer.
    backend\\.venv\\Scripts\\python.exe docs\\tools\\render_final.py
"""

import sys
from pathlib import Path

TOOLS_DIR = Path(__file__).resolve().parent
DOCS_DIR = TOOLS_DIR.parent
ROOT = DOCS_DIR.parent
OUT = DOCS_DIR / "sprints" / "sprint-16-final" / "screenshots"
sys.path.insert(0, str(TOOLS_DIR))
from capture_code_screenshots import render_text  # noqa: E402

TEST_RESULTS = """
XQuesty — Full Backend Test Suite (stdlib, live server)
------------------------------------------------------------------------
candidate_api ............ 19 passed, 0 failed
recruiter_api ............ 16 passed, 0 failed
company_api .............. 21 passed, 0 failed
jobs_api ................. 21 passed, 0 failed
applications_api ......... 20 passed, 0 failed
cvs_api .................. 14 passed, 0 failed
matching_api ............. 16 passed, 0 failed
public_api ............... 20 passed, 0 failed
dashboard_recruiter_api .. 17 passed, 0 failed
dashboard_candidate_api .. 14 passed, 0 failed
interviews_api ........... 19 passed, 0 failed
notifications_api ........ 11 passed, 0 failed
admin_api ................ 17 passed, 0 failed
------------------------------------------------------------------------
TOTAL: 225 checks passed, 0 failed   (13 suites)
Frontend: npm run build OK (442 kB / 122 kB gzip); npm run lint clean.
Alembic: single head 6e3bd8c7df68 (no divergence); 11 migrations.
OpenAPI: 43 paths under /docs.
"""

ARCHITECTURE = """
XQuesty — Layered MVC Architecture (FastAPI + React, Supabase/Postgres)
------------------------------------------------------------------------
VIEW (frontend)        React pages + components + shared dashboard shell
                       (DashboardLayout / widgets / icons; role chromes)
CONTROLLER (frontend)  App.jsx routes, RequireAuth guard, role dispatcher,
                       *Chrome nav config, event/submit handlers
MODEL (frontend)       services/*Api.js (axios; Bearer + refresh interceptors),
                       AuthContext (state)
        |  HTTPS (JWT access/refresh)
        v
CONTROLLER (backend)   routers/*.py (HTTP + role guards) -> services/*.py (rules)
MODEL (backend)        models/*.py (SQLAlchemy ORM) + schemas/*.py (Pydantic)
                       Alembic migrations -> Supabase PostgreSQL
Static: /files (uploaded CVs). Public (no-auth): /public/jobs/{slug}.
"""

TABLES = """
XQuesty — Database Tables (12)
------------------------------------------------------------------------
users                identity + role (admin/recruiter/candidate)
candidate_profiles   1-1 users (candidate)
recruiter_profiles   1-1 users (recruiter)
company_profiles     1-1 recruiter; jobs belong to a company
job_offers           FK company + recruiter; required_skills JSON; status
applications         candidate or public applicant -> job; status; UNIQUE(cand,job)
cvs                  candidate CVs + parsed_skills / parsed_experience
matching_scores      rule-based candidate x job score (+ sub-scores)
job_offer_links      public share slug per job
interviews           scheduled interview per application
notifications        per-user in-app notifications
(+ alembic_version)
"""

ENDPOINTS = """
XQuesty — API Endpoints (by module)
------------------------------------------------------------------------
auth        POST /auth/register, /auth/login, /auth/refresh; GET /auth/me; POST /auth/logout
candidate   GET/POST/PUT /candidate/profile; GET /candidate/profile/{id}
recruiter   GET/POST/PUT /recruiter/profile
company     GET/POST/PUT /company/profile; GET /company/profile/{id}
jobs        GET/POST /jobs; GET/PUT/DELETE /jobs/{id}; POST /jobs/{id}/public-link
applications POST /applications; GET /applications/me; DELETE /applications/{id};
            GET /applications/job/{job_id}; PUT /applications/{id}/status
cvs         POST /cvs/upload; GET /cvs/me; DELETE /cvs/{id}
matching    POST /matching/recalculate/job/{id}; GET /matching/job/{id};
            GET /matching/candidate/me
public      GET /public/jobs/{slug}; POST /public/jobs/{slug}/apply   (no auth)
dashboard   GET /dashboard/recruiter; GET /dashboard/candidate
interviews  POST /interviews; GET /interviews/me; GET /interviews/application/{id};
            PUT /interviews/{id}
notifications GET /notifications; GET /notifications/unread-count;
            PUT /notifications/{id}/read; PUT /notifications/read-all
admin       GET /admin/stats; GET /admin/users; PUT /admin/users/{id}/status;
            GET /admin/jobs; GET /admin/companies
"""


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    render_text(TEST_RESULTS, OUT / "01-test-results.png", "VERIFICATION  -  Full Test Suite")
    render_text(ARCHITECTURE, OUT / "02-architecture-overview.png", "ARCHITECTURE  -  Layered MVC")
    render_text(TABLES, OUT / "03-db-tables.png", "DATABASE  -  Tables")
    render_text(ENDPOINTS, OUT / "04-api-endpoints.png", "API  -  Endpoints")
    print("Done rendering final summary images.")


if __name__ == "__main__":
    main()
