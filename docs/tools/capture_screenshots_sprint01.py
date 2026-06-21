"""
docs/tools/capture_screenshots_sprint01.py
===========================================
Automatically capture the Sprint 1 (Landing Page) screenshots with Playwright.

Only the FRONTEND is needed — the landing page makes no backend calls. This
script starts the Vite dev server, verifies the page actually rendered (so a
blank/broken build fails loudly), captures full-page + per-section + mobile
shots, then stops the server.

Usage:
    python docs/tools/capture_screenshots_sprint01.py

Prereqs: playwright (+ chromium) and the frontend's npm deps installed.
"""

import os
import subprocess
import time
import urllib.request
from pathlib import Path

TOOLS_DIR = Path(__file__).resolve().parent
DOCS_DIR = TOOLS_DIR.parent
ROOT = DOCS_DIR.parent
FRONTEND = ROOT / "frontend"
SCREENSHOTS = DOCS_DIR / "sprints" / "sprint-01-landing-page" / "screenshots"
FRONTEND_URL = "http://localhost:5173"

# (filename, CSS selector) for the per-section element screenshots.
SECTIONS = [
    ("02-navbar.png", "header"),
    ("03-hero-section.png", "#top"),
    ("04-features-section.png", "#features"),
    ("05-how-it-works-section.png", "#how-it-works"),
    ("06-pricing-section.png", "#pricing"),
    ("07-faq-section.png", "#faq"),
    ("08-footer.png", "footer"),
]


def wait_for(url: str, timeout: int = 120) -> bool:
    deadline = time.time() + timeout
    while time.time() < deadline:
        try:
            with urllib.request.urlopen(url, timeout=2) as resp:
                if resp.status == 200:
                    return True
        except Exception:
            time.sleep(1)
    return False


def is_up(url: str) -> bool:
    try:
        with urllib.request.urlopen(url, timeout=2) as resp:
            return resp.status == 200
    except Exception:
        return False


def start_frontend(log_path: Path):
    fh = open(log_path, "w", encoding="utf-8", errors="replace")
    npm = "npm.cmd" if os.name == "nt" else "npm"
    proc = subprocess.Popen(
        [npm, "run", "dev", "--", "--port", "5173", "--strictPort"],
        cwd=str(FRONTEND), stdout=fh, stderr=subprocess.STDOUT,
    )
    return proc, fh


def stop(proc):
    if proc is None:
        return
    proc.terminate()
    try:
        proc.wait(timeout=10)
    except Exception:
        proc.kill()


def capture():
    from playwright.sync_api import sync_playwright

    with sync_playwright() as pw:
        browser = pw.chromium.launch()

        # ---- Desktop ----
        page = browser.new_page(viewport={"width": 1366, "height": 900})
        page.goto(FRONTEND_URL, wait_until="networkidle")

        # Sanity: the page must have actually rendered (not a blank root).
        page.wait_for_selector("text=Get hired", timeout=15000)
        page.wait_for_selector("#features", timeout=15000)
        print("  render check OK (hero + sections present)")

        # 01 — full landing page
        page.screenshot(path=str(SCREENSHOTS / "01-landing-home-desktop.png"), full_page=True)
        print("  saved 01-landing-home-desktop.png")

        # 02..08 — per-section element shots
        for filename, selector in SECTIONS:
            page.locator(selector).first.scroll_into_view_if_needed()
            page.locator(selector).first.screenshot(path=str(SCREENSHOTS / filename))
            print(f"  saved {filename}")

        # ---- Mobile (09) ----
        mobile = browser.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=2)
        mpage = mobile.new_page()
        mpage.goto(FRONTEND_URL, wait_until="networkidle")
        mpage.wait_for_selector("text=Get hired", timeout=15000)
        # Open the hamburger menu so the shot clearly shows the mobile nav.
        mpage.locator("button[aria-label='Toggle menu']").click()
        mpage.wait_for_timeout(400)
        mpage.screenshot(path=str(SCREENSHOTS / "09-mobile-responsive.png"))
        print("  saved 09-mobile-responsive.png")

        browser.close()


def main():
    SCREENSHOTS.mkdir(parents=True, exist_ok=True)
    print(f"Capturing Sprint 1 screenshots into: {SCREENSHOTS}")

    if is_up(FRONTEND_URL):
        raise SystemExit("Port 5173 is already in use. Close any running Vite "
                         "server (e.g. run-frontend.bat) and try again.")

    log = TOOLS_DIR / "_frontend_s1.log"
    proc, fh = start_frontend(log)
    try:
        if not wait_for(FRONTEND_URL, timeout=120):
            raise SystemExit("Vite did not start; see log output.")
        print("  frontend ready")
        capture()
    finally:
        print("Stopping frontend...")
        stop(proc)
        fh.close()
        try:
            log.unlink()
        except OSError:
            pass

    print("\nDone. Next: python docs/tools/build_pdf.py 1")


if __name__ == "__main__":
    main()
