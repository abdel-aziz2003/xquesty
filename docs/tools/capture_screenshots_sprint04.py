"""
docs/tools/capture_screenshots_sprint04.py
==========================================
Capture the Sprint 4 (Recruiter Module) UI/API screenshots with Playwright.

Assumes the backend (http://localhost:8000) and frontend dev server
(http://localhost:5173) are already running. Ports can be overridden with the
FRONTEND_URL / BACKEND_URL env vars. It then:
  1. registers a throwaway RECRUITER account through the UI,
  2. screenshots the professional Recruiter Dashboard (Stitch-first redesign),
  3. opens /recruiter/profile (empty create form) via the sidebar "Company" nav,
  4. fills the form and screenshots it,
  5. submits, then screenshots the saved (edit) view,
  6. screenshots the Swagger POST /recruiter/profile endpoint.

Saves into docs/sprints/sprint-04-recruiter-module/screenshots/:
  04-profile-page-empty.png, 05-profile-page-filled.png, 06-edit-profile.png,
  07-dashboard-profile-link.png, 03-create-profile-api.png

Auto-rendered by capture_code_screenshots.py:
  01-recruiter-table.png, 02-recruiter-migration.png, 08-mvc-flow-recruiter.png,
  and the *-code.png shots.
"""

import os
import sys
import time
import urllib.request
from pathlib import Path

TOOLS_DIR = Path(__file__).resolve().parent
DOCS_DIR = TOOLS_DIR.parent
SCREENSHOTS = DOCS_DIR / "sprints" / "sprint-04-recruiter-module" / "screenshots"
FRONTEND_URL = os.environ.get("FRONTEND_URL", "http://localhost:5173")
BACKEND_URL = os.environ.get("BACKEND_URL", "http://localhost:8000")

TEST_EMAIL = f"sprint4_rec_{int(time.time())}@example.com"
TEST_PASSWORD = "supersecret123"

results = []


def check(name, cond):
    results.append((name, bool(cond)))
    print(f"{'PASS' if cond else 'FAIL'}  {name}")


def is_up(url):
    try:
        with urllib.request.urlopen(url, timeout=2) as r:
            return r.status == 200
    except Exception:
        return False


def run():
    from playwright.sync_api import sync_playwright

    SCREENSHOTS.mkdir(parents=True, exist_ok=True)

    with sync_playwright() as pw:
        browser = pw.chromium.launch()
        page = browser.new_page(viewport={"width": 1366, "height": 900})

        # --- Register a RECRUITER through the UI -> dashboard ----------------
        page.goto(f"{FRONTEND_URL}/register", wait_until="networkidle")
        page.fill("#email", TEST_EMAIL)
        page.fill("#password", TEST_PASSWORD)
        page.select_option("#role", "recruiter")
        page.get_by_role("button", name="Create account").click()
        page.wait_for_url("**/dashboard", timeout=12000)
        check("Register (recruiter) opens /dashboard", page.url.endswith("/dashboard"))

        # --- Professional Recruiter Dashboard (Stitch-first redesign) -------
        # Dashboard.jsx is now a role dispatcher: a recruiter lands on the
        # RecruiterDashboard (welcome + active-jobs stats + pipeline + nav).
        page.wait_for_selector("text=Welcome back", timeout=8000)
        check("Recruiter dashboard renders (welcome header)", "Welcome back" in page.inner_text("body"))
        check("Recruiter dashboard shows pipeline", "Candidate Pipeline" in page.inner_text("body"))
        page.screenshot(path=str(SCREENSHOTS / "07-dashboard-profile-link.png"), full_page=True)

        # --- Go to the profile page via the sidebar "Company" nav -----------
        page.get_by_role("button", name="Company", exact=True).first.click()
        page.wait_for_url("**/recruiter/profile", timeout=8000)
        page.wait_for_selector("text=Create your recruiter profile", timeout=8000)
        check("Profile page opens in CREATE mode", "Create your recruiter profile" in page.inner_text("body"))
        page.screenshot(path=str(SCREENSHOTS / "04-profile-page-empty.png"))

        # --- Fill the form ---------------------------------------------------
        page.fill("#first_name", "Karim")
        page.fill("#last_name", "Smith")
        page.fill("#phone", "+212 600-998877")
        page.fill("#position", "Senior Technical Recruiter")
        page.fill("#department", "Engineering")
        page.fill("#bio", "Hiring backend engineers for XQuesty.")
        page.screenshot(path=str(SCREENSHOTS / "05-profile-page-filled.png"))

        # --- Submit -> saved (edit) view ------------------------------------
        page.get_by_role("button", name="Create profile").click()
        page.wait_for_selector("h1:has-text('My recruiter profile')", timeout=15000)
        check("Create succeeded -> page in EDIT mode", "My recruiter profile" in page.inner_text("body"))
        check("Saved value shown (first_name)", page.input_value("#first_name") == "Karim")
        page.reload(wait_until="networkidle")
        page.wait_for_selector("h1:has-text('My recruiter profile')", timeout=10000)
        check("Profile persists after reload (EDIT mode)", "My recruiter profile" in page.inner_text("body"))
        page.screenshot(path=str(SCREENSHOTS / "06-edit-profile.png"))

        # --- Swagger: POST /recruiter/profile -------------------------------
        page.goto(f"{BACKEND_URL}/docs", wait_until="networkidle")
        page.wait_for_selector("text=Recruiter", timeout=10000)
        try:
            page.get_by_role("button", name="Recruiter").first.click()
            time.sleep(1)
        except Exception:
            pass
        page.screenshot(path=str(SCREENSHOTS / "03-create-profile-api.png"), full_page=True)
        check("Swagger shows Recruiter endpoints", "recruiter/profile" in page.inner_text("body").lower())

        browser.close()


def main():
    if not is_up(f"{BACKEND_URL}/health"):
        print(f"Backend not reachable at {BACKEND_URL} — start it first.")
        sys.exit(2)
    if not is_up(FRONTEND_URL):
        print(f"Frontend not reachable at {FRONTEND_URL} — run `npm run dev` first.")
        sys.exit(2)
    run()
    passed = sum(1 for _, ok in results if ok)
    print(f"\n{passed}/{len(results)} checks passed. Screenshots in {SCREENSHOTS}")
    sys.exit(0 if passed == len(results) else 1)


if __name__ == "__main__":
    main()
