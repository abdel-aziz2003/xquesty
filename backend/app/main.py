"""
app/main.py
===========
MVC ROLE: **CONTROLLER** (backend, application entry point). Creates the FastAPI
app, wires CORS, mounts the feature routers (Controllers), and exposes the
health endpoints. It is the composition root that assembles the Controller layer.

The ENTRY POINT of the backend.

Running:

    uvicorn app.main:app --reload

tells uvicorn to import this file, grab the object named `app`, and
serve it. That `app` object is the entire FastAPI application.

In Sprint 0 it only exposes two tiny "health" endpoints so we can
prove the server runs. Real feature routers are added from Sprint 1.
"""

from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from app.core.config import settings
from app.routers import (
    admin, admin_applications, admin_companies, admin_jobs, admin_matching,
    admin_settings, admin_users, application, auth, candidate, company, cv,
    dashboard, interview, job, matching, notification, public, recruiter,
)

# Create the application instance. The title/description/version here
# are what you see at the top of the auto-generated docs (/docs).
app = FastAPI(
    title=settings.APP_NAME,
    version="0.1.0",
    description="XQuesty — Intelligent Recruitment Platform API",
)

# CORS = Cross-Origin Resource Sharing.
# The React frontend runs on a DIFFERENT origin (http://localhost:5173)
# than the API (http://localhost:8000). Browsers block such cross-origin
# calls unless the server explicitly allows them. This middleware does that.
app.add_middleware(
    CORSMiddleware,
    allow_origins=[settings.FRONTEND_ORIGIN],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
    # Sprint 18: let the browser read the pagination total from list endpoints.
    expose_headers=["X-Total-Count"],
)

# --- Feature routers ---
app.include_router(auth.router)
app.include_router(candidate.router)
app.include_router(recruiter.router)
app.include_router(company.router)
app.include_router(job.router)
app.include_router(application.router)
app.include_router(cv.router)
app.include_router(matching.router)
app.include_router(public.link_router)
app.include_router(public.public_router)
app.include_router(dashboard.router)
app.include_router(interview.router)
app.include_router(notification.router)
app.include_router(admin.router)
# Sprint 17 — Advanced Admin Control Center
app.include_router(admin_users.router)
app.include_router(admin_settings.router)
app.include_router(admin_jobs.router)
app.include_router(admin_companies.router)
app.include_router(admin_matching.router)
app.include_router(admin_applications.router)

# Serve uploaded files (e.g. CVs, admin avatars) read-only at /files. Sprints 8/17.
_UPLOADS = Path(__file__).resolve().parents[1] / "uploads"
(_UPLOADS / "avatars").mkdir(parents=True, exist_ok=True)
app.mount("/files", StaticFiles(directory=str(_UPLOADS)), name="files")


@app.get("/", tags=["Health"])
def root():
    """Basic landing endpoint — confirms the API is up and which env it runs in."""
    return {
        "app": settings.APP_NAME,
        "status": "running",
        "env": settings.APP_ENV,
    }


@app.get("/health", tags=["Health"])
def health_check():
    """Machine-readable health check (used later by monitoring/deployment)."""
    return {"status": "ok"}
