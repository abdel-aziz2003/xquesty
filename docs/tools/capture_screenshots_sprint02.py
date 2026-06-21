"""
docs/tools/capture_screenshots_sprint02.py
==========================================
Sprint 2 (Authentication) — automated browser test + screenshot capture.

Unlike the Sprint 1 script, this one needs BOTH servers running:
  * frontend (Vite)  on http://localhost:5173
  * backend  (FastAPI -> Supabase Postgres) on http://localhost:8000

It does NOT start/stop them — start them with run-all.bat first. It then:
  1. clicks the real landing CTAs and asserts they navigate (the Sprint 2 fix),
  2. registers a throwaway account and asserts the dashboard shows email + role,
  3. logs out and asserts the protected route redirects a guest to /login,
and saves the screenshots used in sprint-02-authentication.pdf.

Usage:
    python docs/tools/capture_screenshots_sprint02.py
"""

import sys
import time
import urllib.request
from pathlib import Path

TOOLS_DIR = Path(__file__).resolve().parent
DOCS_DIR = TOOLS_DIR.parent
SCREENSHOTS = DOCS_DIR / "sprints" / "sprint-02-authentication" / "screenshots"
FRONTEND_URL = "http://localhost:5173"
BACKEND_URL = "http://localhost:8000"

# A unique throwaway account so re-runs never collide.
TEST_EMAIL = f"sprint2_test_{int(time.time())}@example.com"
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

    with sync_playwright() as pw:
        browser = pw.chromium.launch()
        page = browser.new_page(viewport={"width": 1366, "height": 900})

        # --- Landing renders -------------------------------------------------
        page.goto(FRONTEND_URL, wait_until="networkidle")
        page.wait_for_selector("text=Get hired", timeout=15000)
        page.screenshot(path=str(SCREENSHOTS / "01-landing-top.png"))
        check("Landing page renders", True)

        # --- Navbar 'Get Started' -> /register (THE Sprint 2 button fix) -----
        page.locator("header").get_by_role("button", name="Get Started").click()
        page.wait_for_url("**/register", timeout=8000)
        check("Navbar 'Get Started' navigates to /register", page.url.endswith("/register"))
        page.wait_for_selector("text=Create your account", timeout=8000)
        page.screenshot(path=str(SCREENSHOTS / "02-register-page.png"))

        # --- Back to landing, navbar 'Login' -> /login -----------------------
        page.goto(FRONTEND_URL, wait_until="networkidle")
        page.wait_for_selector("text=Get hired", timeout=15000)
        page.locator("header").get_by_role("button", name="Log in").click()
        page.wait_for_url("**/login", timeout=8000)
        check("Navbar 'Login' navigates to /login", page.url.endswith("/login"))
        page.wait_for_selector("text=Welcome back", timeout=8000)
        page.screenshot(path=str(SCREENSHOTS / "03-login-page.png"))

        # --- 'Forgot password?' link -> info placeholder page ----------------
        page.get_by_role("link", name="Forgot password?").click()
        page.wait_for_url("**/forgot-password", timeout=8000)
        check("'Forgot password?' navigates to /forgot-password", page.url.endswith("/forgot-password"))
        page.wait_for_selector("text=Reset your password", timeout=8000)
        page.screenshot(path=str(SCREENSHOTS / "06-forgot-password-page.png"))

        # --- Register a new account -> dashboard -----------------------------
        page.goto(f"{FRONTEND_URL}/register", wait_until="networkidle")
        page.fill("#email", TEST_EMAIL)
        page.fill("#password", TEST_PASSWORD)
        page.select_option("#role", "recruiter")
        page.get_by_role("button", name="Create account").click()
        page.wait_for_url("**/dashboard", timeout=12000)
        check("Register logs in and opens /dashboard", page.url.endswith("/dashboard"))
        body = page.inner_text("body")
        check("Dashboard shows the registered email", TEST_EMAIL in body)
        check("Dashboard shows the role", "recruiter" in body.lower())
        page.screenshot(path=str(SCREENSHOTS / "04-dashboard-authenticated.png"))

        # --- Session persistence: reload, still on dashboard -----------------
        page.reload(wait_until="networkidle")
        check("Session persists after reload", page.url.endswith("/dashboard") and TEST_EMAIL in page.inner_text("body"))

        # --- Logout ----------------------------------------------------------
        page.get_by_role("button", name="Log out").click()
        page.wait_for_url(f"{FRONTEND_URL}/", timeout=8000)
        check("Logout returns to landing", page.url.rstrip("/") == FRONTEND_URL)

        # --- Login again with the same account -> dashboard ------------------
        page.goto(f"{FRONTEND_URL}/login", wait_until="networkidle")
        page.fill("#email", TEST_EMAIL)
        page.fill("#password", TEST_PASSWORD)
        page.get_by_role("button", name="Log in").click()
        page.wait_for_url("**/dashboard", timeout=12000)
        check("Login with existing account opens /dashboard", page.url.endswith("/dashboard"))

        # --- Protected route guard: guest -> /login --------------------------
        page.evaluate("() => localStorage.clear()")
        page.goto(f"{FRONTEND_URL}/dashboard", wait_until="networkidle")
        page.wait_for_url("**/login", timeout=8000)
        check("Guest visiting /dashboard is redirected to /login", page.url.endswith("/login"))
        page.screenshot(path=str(SCREENSHOTS / "05-protected-route-redirect.png"))

        # --- CTA section button (extra proof) --------------------------------
        page.goto(FRONTEND_URL, wait_until="networkidle")
        page.get_by_role("button", name="Get Started").last.click()
        page.wait_for_url("**/register", timeout=8000)
        check("CTA-section 'Get Started' navigates to /register", page.url.endswith("/register"))

        browser.close()


def main():
    SCREENSHOTS.mkdir(parents=True, exist_ok=True)
    if not is_up(FRONTEND_URL):
        raise SystemExit(f"Frontend not reachable at {FRONTEND_URL}. Start it (run-all.bat) first.")
    if not is_up(f"{BACKEND_URL}/health"):
        raise SystemExit(f"Backend not reachable at {BACKEND_URL}/health. Start it (run-all.bat) first.")

    print(f"Test account: {TEST_EMAIL}\n")
    run()

    passed = sum(1 for _, ok in results if ok)
    print(f"\n==== {passed}/{len(results)} checks passed ====")
    print(f"TEST_EMAIL={TEST_EMAIL}")  # printed so the runner can clean it up
    sys.exit(0 if passed == len(results) else 1)


if __name__ == "__main__":
    main()
