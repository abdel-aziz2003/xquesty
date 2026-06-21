"""
docs/tools/capture_screenshots_sprint05.py
==========================================
Capture the Sprint 5 (Company Module) UI/API screenshots with Playwright.

Assumes the backend and frontend dev server are running. Defaults:
  FRONTEND_URL=http://localhost:5173   BACKEND_URL=http://localhost:8000
Override with env vars when using non-default ports, e.g.:
  FRONTEND_URL=http://localhost:5188 BACKEND_URL=http://localhost:8125 python ...

It then:
  1. registers a throwaway RECRUITER account through the UI -> dashboard,
  2. screenshots the recruiter dashboard ("Company" nav),
  3. opens /company/profile via the sidebar "Company" item (empty create form),
  4. fills the form and screenshots it,
  5. submits, then screenshots the saved company (VIEW mode),
  6. screenshots the Swagger Company endpoints,
  7. screenshots a mobile-width company view.

Saves into docs/sprints/sprint-05-company-module/screenshots/:
  02-company-api.png, 03-company-profile-empty.png, 04-company-profile-filled.png,
  05-company-edit.png, 06-company-dashboard-link.png, 07-company-mobile.png
"""

import os
import sys
import time
import urllib.request
from pathlib import Path

TOOLS_DIR = Path(__file__).resolve().parent
DOCS_DIR = TOOLS_DIR.parent
SCREENSHOTS = DOCS_DIR / "sprints" / "sprint-05-company-module" / "screenshots"
FRONTEND_URL = os.environ.get("FRONTEND_URL", "http://localhost:5173")
BACKEND_URL = os.environ.get("BACKEND_URL", "http://localhost:8000")

TEST_EMAIL = f"sprint5_company_{int(time.time())}@example.com"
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

        # --- Recruiter dashboard ("Company" nav) ----------------------------
        page.wait_for_selector("text=Welcome back", timeout=8000)
        check("Recruiter dashboard renders", "Welcome back" in page.inner_text("body"))
        page.screenshot(path=str(SCREENSHOTS / "06-company-dashboard-link.png"), full_page=True)

        # --- Open the Company page via the sidebar "Company" nav ------------
        page.get_by_role("button", name="Company", exact=True).first.click()
        page.wait_for_url("**/company/profile", timeout=8000)
        page.wait_for_selector("text=Create your company profile", timeout=8000)
        check("Company page opens in CREATE mode", "Create your company profile" in page.inner_text("body"))
        page.screenshot(path=str(SCREENSHOTS / "03-company-profile-empty.png"), full_page=True)

        # --- Fill the form ---------------------------------------------------
        page.fill("#company_name", "Acme Corp")
        page.fill("#industry", "Technology · Software")
        page.fill("#website", "https://acme.com")
        page.fill("#location", "San Francisco, CA")
        page.select_option("#company_size", "201-500")
        page.fill("#logo_url", "https://acme.com/logo.png")
        page.fill("#linkedin_url", "https://linkedin.com/company/acme")
        page.fill("#description", "Cloud-native infrastructure and AI-driven analytics.")
        page.screenshot(path=str(SCREENSHOTS / "04-company-profile-filled.png"), full_page=True)

        # --- Submit -> saved (VIEW) mode ------------------------------------
        page.get_by_role("button", name="Create company").click()
        page.wait_for_selector("button:has-text('Edit company')", timeout=15000)
        check("Create succeeded -> VIEW mode (Edit company shown)", "Edit company" in page.inner_text("body"))
        check("Saved company name shown", "Acme Corp" in page.inner_text("body"))
        # Reload to prove persistence (still VIEW mode after refresh).
        page.reload(wait_until="networkidle")
        page.wait_for_selector("button:has-text('Edit company')", timeout=10000)
        check("Company persists after reload", "Acme Corp" in page.inner_text("body"))
        page.screenshot(path=str(SCREENSHOTS / "05-company-edit.png"), full_page=True)

        # --- Swagger: Company endpoints -------------------------------------
        page.goto(f"{BACKEND_URL}/docs", wait_until="networkidle")
        page.wait_for_selector("text=Company", timeout=10000)
        try:
            page.get_by_role("button", name="Company").first.click()
            time.sleep(1)
        except Exception:
            pass
        page.screenshot(path=str(SCREENSHOTS / "02-company-api.png"), full_page=True)
        check("Swagger shows Company endpoints", "company/profile" in page.inner_text("body").lower())

        # --- Mobile view of the company page --------------------------------
        page.set_viewport_size({"width": 390, "height": 844})
        page.goto(f"{FRONTEND_URL}/company/profile", wait_until="networkidle")
        page.wait_for_selector("text=Acme Corp", timeout=10000)
        check("Mobile company view renders", "Acme Corp" in page.inner_text("body"))
        page.screenshot(path=str(SCREENSHOTS / "07-company-mobile.png"), full_page=True)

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
