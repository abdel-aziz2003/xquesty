"""
docs/tools/capture_sprint18.py
==============================
Capture the Sprint 18 Admin Users states (loaded+paginated, skeleton, error)
from the running app into the sprint screenshots folder.

Prereq: backend on :8000, frontend (vite) on :5173, admin seeded.
    python docs/tools/capture_sprint18.py
"""

from pathlib import Path

from playwright.sync_api import sync_playwright

FRONTEND = "http://localhost:5173"
SHOTS = Path(__file__).resolve().parents[1] / "sprints" / "sprint-18-performance-optimization" / "screenshots"
SHOTS.mkdir(parents=True, exist_ok=True)
ADMIN_EMAIL = "admin@xquesty.com"
ADMIN_PW = "Admin!2345"


def login(page):
    page.goto(f"{FRONTEND}/login", wait_until="networkidle")
    page.fill('input[type="email"]', ADMIN_EMAIL)
    page.fill('input[type="password"]', ADMIN_PW)
    page.click('button[type="submit"]')
    page.wait_for_url("**/dashboard", timeout=15000)


def main():
    with sync_playwright() as p:
        browser = p.chromium.launch()
        ctx = browser.new_context(viewport={"width": 1366, "height": 900})
        page = ctx.new_page()

        login(page)

        # 1. Loaded + paginated state.
        page.goto(f"{FRONTEND}/admin/users", wait_until="networkidle")
        page.wait_for_timeout(1200)
        page.screenshot(path=str(SHOTS / "02-admin-users-paginated.png"))
        print("captured 02-admin-users-paginated.png")

        # Only intercept the API XHR (port 8000), NOT the SPA page navigation.
        API_GLOB = "**localhost:8000/admin/users**"

        # 2. Error state — make the API fail so the retryable error shows.
        page3 = ctx.new_page()
        page3.route(API_GLOB, lambda r: r.fulfill(status=500, content_type="application/json", body='{"detail":"boom"}'))
        page3.goto(f"{FRONTEND}/admin/users", wait_until="domcontentloaded")
        page3.wait_for_timeout(1500)
        page3.screenshot(path=str(SHOTS / "03-admin-users-error.png"))
        print("captured 03-admin-users-error.png")
        page3.unroute_all(behavior="ignoreErrors")
        page3.close()

        # 3. Skeleton state — delay the API response so the shimmer is visible.
        # Done last: its in-flight delayed route is torn down with ignoreErrors.
        page2 = ctx.new_page()
        page2.route(API_GLOB, lambda r: (page2.wait_for_timeout(3000), r.continue_()))
        page2.goto(f"{FRONTEND}/admin/users", wait_until="domcontentloaded")
        page2.wait_for_timeout(900)
        page2.screenshot(path=str(SHOTS / "01-admin-users-skeleton.png"))
        print("captured 01-admin-users-skeleton.png")
        page2.unroute_all(behavior="ignoreErrors")
        page2.close()

        browser.close()


if __name__ == "__main__":
    main()
