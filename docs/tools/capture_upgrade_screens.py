"""
docs/tools/capture_upgrade_screens.py
=====================================
Capture live UI screenshots for the Recruiter Dashboard / Job Sharing /
Applicants upgrade (Sprints 6/7/10/11) and drop them into each sprint's
screenshots/ folder under the names the docs reference.

Assumes a FRESH backend is already running on http://127.0.0.1:8127 (started from
the current code). Starts a Vite dev server on http://localhost:5173 (which the
backend's CORS allows), seeds a recruiter+company+job and a candidate applicant
via the API, then screenshots the pages with Playwright (headless Chromium).

Usage (from project root):
    backend/.venv/Scripts/python.exe docs/tools/capture_upgrade_screens.py
"""

import json
import subprocess
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SPRINTS = ROOT / "docs" / "sprints"
API = "http://127.0.0.1:8129"
WEB = "http://localhost:5188"
VITE_PORT = "5188"
PW = "Passw0rd!23"
STAMP = int(time.time())
REC = f"shot_rec_{STAMP}@example.com"
CAND = f"shot_cand_{STAMP}@example.com"


def req(method, path, token=None, body=None, form=None):
    url = f"{API}{path}"
    headers = {}
    data = None
    if body is not None:
        data = json.dumps(body).encode()
        headers["Content-Type"] = "application/json"
    elif form is not None:
        data = urllib.parse.urlencode(form).encode()
        headers["Content-Type"] = "application/x-www-form-urlencoded"
    if token:
        headers["Authorization"] = f"Bearer {token}"
    r = urllib.request.Request(url, data=data, headers=headers, method=method)
    try:
        with urllib.request.urlopen(r) as resp:
            b = resp.read().decode()
            return resp.status, (json.loads(b) if b else {})
    except urllib.error.HTTPError as e:
        b = e.read().decode()
        try:
            return e.code, json.loads(b)
        except json.JSONDecodeError:
            return e.code, b


def login(email, role):
    req("POST", "/auth/register", body={"email": email, "password": PW, "role": role})
    s, d = req("POST", "/auth/login", form={"username": email, "password": PW})
    assert s == 200, f"login {email}: {s} {d}"
    return d["access_token"]


def seed():
    rec = login(REC, "recruiter")
    cand = login(CAND, "candidate")
    # Recruiter profile + company + job.
    req("PUT", "/recruiter/me", token=rec, body={"first_name": "Rita", "last_name": "Cruz", "position": "Lead Recruiter", "department": "Talent"})
    req("POST", "/company/profile", token=rec, body={"company_name": "Acme Corp", "industry": "Software", "location": "Lisbon"})
    s, job = req("POST", "/jobs", token=rec, body={
        "title": "Senior Backend Engineer", "description": "Build and scale our APIs.",
        "location": "Lisbon", "employment_type": "Full-time", "experience_level": "Senior",
        "salary_min": 60000, "salary_max": 90000,
        "required_skills": ["Python", "FastAPI", "PostgreSQL"], "status": "open",
    })
    job_id = job["id"]
    slug = job.get("public_slug")
    # Candidate profile + apply + matching.
    req("PUT", "/candidate/me", token=cand, body={"first_name": "Sam", "last_name": "Lee", "headline": "Backend Engineer", "city": "Porto", "country": "Portugal"})
    sc, capp = req("POST", "/applications", token=cand, body={"job_offer_id": job_id})
    req("POST", f"/matching/recalculate/job/{job_id}", token=rec)
    s, applicants = req("GET", f"/jobs/{job_id}/applications", token=rec)
    cand_id = applicants[0]["candidate_id"] if isinstance(applicants, list) and applicants else None
    return {"rec_email": REC, "cand_email": CAND, "job_id": job_id, "slug": slug, "cand_id": cand_id}


def save(sprint_folder, name, png_bytes):
    out = SPRINTS / sprint_folder / "screenshots" / name
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_bytes(png_bytes)
    print("  saved", out.relative_to(ROOT))


def main():
    print("Seeding data via API ...")
    ctx = seed()
    print("  ", ctx)

    print("Starting Vite dev server on :5173 ...")
    env = {"VITE_API_BASE_URL": API}
    import os
    full_env = {**os.environ, **env}
    vite = subprocess.Popen(
        ["npm", "run", "dev", "--", "--host", "--port", VITE_PORT, "--strictPort"],
        cwd=str(ROOT / "frontend"), env=full_env,
        stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, shell=True,
    )
    try:
        # Wait for the dev server.
        for _ in range(40):
            try:
                urllib.request.urlopen(WEB, timeout=2)
                break
            except Exception:
                time.sleep(1)

        from playwright.sync_api import sync_playwright

        with sync_playwright() as p:
            browser = p.chromium.launch()
            page = browser.new_page(viewport={"width": 1440, "height": 900})

            def goto(path):
                page.goto(f"{WEB}{path}", wait_until="networkidle")
                page.wait_for_timeout(900)

            # --- Recruiter login via the form ---
            goto("/login")
            page.fill('input[name="email"]', ctx["rec_email"])
            page.fill('input[name="password"]', PW)
            page.click('button[type="submit"]')
            page.wait_for_timeout(2500)

            # Dashboard + open the profile dropdown.
            goto("/dashboard")
            try:
                page.click('button[aria-label="Open profile menu"]')
                page.wait_for_timeout(700)
            except Exception:
                pass
            save("sprint-11-recruiter-dashboard", "01-recruiter-dashboard-dropdown.png", page.screenshot(full_page=True))

            # Settings page (profile tab shows the avatar uploader).
            goto("/recruiter/settings")
            save("sprint-11-recruiter-dashboard", "02-recruiter-settings-page.png", page.screenshot(full_page=True))
            save("sprint-11-recruiter-dashboard", "03-recruiter-avatar-upload.png", page.screenshot(full_page=True))

            # Job offers list.
            goto("/jobs")
            save("sprint-06-job-offers", "01-recruiter-job-offers-list.png", page.screenshot(full_page=True))

            # Job details: public-link card + applicants.
            goto(f"/jobs/{ctx['job_id']}")
            save("sprint-06-job-offers", "03-job-offer-details.png", page.screenshot(full_page=True))
            save("sprint-06-job-offers", "04-copy-public-link.png", page.screenshot(full_page=True))
            save("sprint-07-applications", "01-job-applicants-list.png", page.screenshot(full_page=True))
            save("sprint-07-applications", "02-applicant-matching-score.png", page.screenshot(full_page=True))

            # Job form (new).
            goto("/jobs/new")
            save("sprint-06-job-offers", "02-job-offer-form.png", page.screenshot(full_page=True))

            # Candidate details for recruiter.
            if ctx["cand_id"]:
                goto(f"/recruiter/candidates/{ctx['cand_id']}")
                save("sprint-07-applications", "03-candidate-details-for-recruiter.png", page.screenshot(full_page=True))
                save("sprint-07-applications", "04-application-status-update.png", page.screenshot(full_page=True))

            # Public job page as a logged-in RECRUITER (blocked apply).
            if ctx["slug"]:
                goto(f"/public/jobs/{ctx['slug']}")
                save("sprint-10-public-links", "04-public-apply-blocked-recruiter.png", page.screenshot(full_page=True))

            # --- Guest (no auth) context for the public page ---
            guest = browser.new_context(viewport={"width": 1440, "height": 900})
            gp = guest.new_page()
            if ctx["slug"]:
                gp.goto(f"{WEB}/public/jobs/{ctx['slug']}", wait_until="networkidle")
                gp.wait_for_timeout(900)
                save("sprint-10-public-links", "01-public-job-page.png", gp.screenshot(full_page=True))
                save("sprint-10-public-links", "02-public-apply-not-logged-in.png", gp.screenshot(full_page=True))

            browser.close()
        print("Screenshots captured.")
    finally:
        vite.terminate()
        try:
            vite.wait(timeout=10)
        except Exception:
            vite.kill()


if __name__ == "__main__":
    main()
