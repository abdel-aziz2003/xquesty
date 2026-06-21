"""
docs/tools/capture_screenshots_sprint03.py
==========================================
Capture the Sprint 3 (Candidate Module) UI/API screenshots with Playwright.

It assumes the backend (http://localhost:8000) and the frontend dev server
(http://localhost:5173) are already running — start them with run-all.bat (or
`uvicorn app.main:app` + `npm run dev`) first. It then:
  1. registers a throwaway CANDIDATE account through the UI,
  2. screenshots the professional Candidate Dashboard (Stitch-first redesign),
  3. opens /candidate/profile (empty create form) via the sidebar "My Profile" nav,
  4. fills the form and screenshots it,
  5. submits, then screenshots the saved (edit) view,
  6. screenshots the Swagger POST /candidate/profile endpoint.

Saves into docs/sprints/sprint-03-candidate-module/screenshots/.

Screenshots produced:
  04-profile-page-empty.png, 05-profile-page-filled.png, 06-edit-profile.png,
  07-dashboard-profile-link.png, 03-create-profile-api.png

Left for manual capture (needs the Supabase dashboard):
  01-candidate-table.png   (the candidate_profiles table in Supabase)
Auto-rendered by capture_code_screenshots.py:
  02-candidate-migration.png, 08-mvc-flow-candidate.png, and the *-code.png shots
"""

import os
import sys
import time
import urllib.request
from pathlib import Path

TOOLS_DIR = Path(__file__).resolve().parent
DOCS_DIR = TOOLS_DIR.parent
SCREENSHOTS = DOCS_DIR / "sprints" / "sprint-03-candidate-module" / "screenshots"
# Ports can be overridden (e.g. when the default dev ports are already taken):
#   FRONTEND_URL=http://localhost:5174 BACKEND_URL=http://localhost:8000 python ...
FRONTEND_URL = os.environ.get("FRONTEND_URL", "http://localhost:5173")
BACKEND_URL = os.environ.get("BACKEND_URL", "http://localhost:8000")

TEST_EMAIL = f"sprint3_cand_{int(time.time())}@example.com"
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

        # --- Register a CANDIDATE through the UI -> dashboard ----------------
        page.goto(f"{FRONTEND_URL}/register", wait_until="networkidle")
        page.fill("#email", TEST_EMAIL)
        page.fill("#password", TEST_PASSWORD)
        page.select_option("#role", "candidate")
        page.get_by_role("button", name="Create account").click()
        page.wait_for_url("**/dashboard", timeout=12000)
        check("Register (candidate) opens /dashboard", page.url.endswith("/dashboard"))

        # --- Professional Candidate Dashboard (Stitch-first redesign) -------
        # Dashboard.jsx is now a role dispatcher: a candidate lands on the
        # CandidateDashboard (welcome + status cards + nav + quick actions).
        page.wait_for_selector("text=Welcome back", timeout=8000)
        check("Candidate dashboard renders (welcome header)", "Welcome back" in page.inner_text("body"))
        check("Candidate dashboard shows status cards", "Applications" in page.inner_text("body"))
        page.screenshot(path=str(SCREENSHOTS / "07-dashboard-profile-link.png"), full_page=True)

        # --- Go to the profile page via the sidebar "My Profile" nav --------
        page.get_by_role("button", name="My Profile").first.click()
        page.wait_for_url("**/candidate/profile", timeout=8000)
        page.wait_for_selector("text=Create your profile", timeout=8000)
        check("Profile page opens in CREATE mode", "Create your profile" in page.inner_text("body"))
        page.screenshot(path=str(SCREENSHOTS / "04-profile-page-empty.png"))

        # --- Fill the form ---------------------------------------------------
        page.fill("#first_name", "Amina")
        page.fill("#last_name", "Doe")
        page.fill("#phone", "+212 600-112233")
        page.fill("#headline", "Junior Backend Developer")
        page.fill("#country", "Morocco")
        page.fill("#city", "Rabat")
        page.fill("#profile_picture_url", "https://example.com/amina.png")
        page.fill("#bio", "Learning FastAPI and building XQuesty.")
        page.screenshot(path=str(SCREENSHOTS / "05-profile-page-filled.png"))

        # --- Submit -> saved (edit) view ------------------------------------
        # On a successful create the page switches to EDIT mode (heading
        # "My profile"); the form remounts with the saved values prefilled.
        page.get_by_role("button", name="Create profile").click()
        page.wait_for_selector("h1:has-text('My profile')", timeout=15000)
        check("Create succeeded -> page in EDIT mode", "My profile" in page.inner_text("body"))
        check("Saved value shown (Casablanca/Rabat in form)",
              page.input_value("#first_name") == "Amina")
        # Reload to prove persistence (still EDIT mode after refresh).
        page.reload(wait_until="networkidle")
        page.wait_for_selector("h1:has-text('My profile')", timeout=10000)
        check("Profile persists after reload (EDIT mode)", "My profile" in page.inner_text("body"))
        page.screenshot(path=str(SCREENSHOTS / "06-edit-profile.png"))

        # --- Swagger: POST /candidate/profile -------------------------------
        page.goto(f"{BACKEND_URL}/docs", wait_until="networkidle")
        page.wait_for_selector("text=Candidate", timeout=10000)
        try:
            page.get_by_role("button", name="Candidate").first.click()
            time.sleep(1)
        except Exception:
            pass
        page.screenshot(path=str(SCREENSHOTS / "03-create-profile-api.png"), full_page=True)
        check("Swagger shows Candidate endpoints", "candidate/profile" in page.inner_text("body").lower())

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
