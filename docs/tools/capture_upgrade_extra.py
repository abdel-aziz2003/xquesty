"""
docs/tools/capture_upgrade_extra.py
===================================
Capture the two remaining public-apply screenshots that need specific viewers:
  - 03-public-apply-candidate.png : a candidate who has NOT applied (apply button)
  - 05-public-apply-blocked-admin.png : an admin (blocked message)

Reuses the running backend on :8129 (CORS allows :5188). Seeds a fresh job +
a fresh, non-applied candidate; uses the seeded admin (admin@xquesty.com).
"""

import json
import os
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
PW = "Passw0rd!23"
STAMP = int(time.time())
REC = f"x_rec_{STAMP}@example.com"
CAND = f"x_cand_{STAMP}@example.com"
ADMIN_EMAIL = "admin@xquesty.com"
ADMIN_PW = "Admin!2345"


def req(method, path, token=None, body=None, form=None):
    url = f"{API}{path}"
    headers, data = {}, None
    if body is not None:
        data = json.dumps(body).encode(); headers["Content-Type"] = "application/json"
    elif form is not None:
        data = urllib.parse.urlencode(form).encode(); headers["Content-Type"] = "application/x-www-form-urlencoded"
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


def save(folder, name, png):
    out = SPRINTS / folder / "screenshots" / name
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_bytes(png)
    print("  saved", out.relative_to(ROOT))


def main():
    rec = login(REC, "recruiter")
    login(CAND, "candidate")  # fresh candidate, does NOT apply
    req("PUT", "/recruiter/me", token=rec, body={"first_name": "Ria", "last_name": "Vey"})
    req("POST", "/company/profile", token=rec, body={"company_name": "Globex", "location": "Madrid"})
    s, job = req("POST", "/jobs", token=rec, body={
        "title": "Product Designer", "description": "Design delightful flows.",
        "location": "Madrid", "employment_type": "Full-time", "experience_level": "Mid",
        "required_skills": ["Figma", "UX"], "status": "open",
    })
    slug = job.get("public_slug")
    print("job slug:", slug)

    vite = subprocess.Popen(
        ["npm", "run", "dev", "--", "--host", "--port", "5188", "--strictPort"],
        cwd=str(ROOT / "frontend"), env={**os.environ, "VITE_API_BASE_URL": API},
        stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, shell=True,
    )
    try:
        for _ in range(40):
            try:
                urllib.request.urlopen(WEB, timeout=2); break
            except Exception:
                time.sleep(1)

        from playwright.sync_api import sync_playwright
        with sync_playwright() as p:
            browser = p.chromium.launch()

            def shot_as(email, password, folder, name):
                ctx = browser.new_context(viewport={"width": 1440, "height": 900})
                pg = ctx.new_page()
                pg.goto(f"{WEB}/login", wait_until="networkidle"); pg.wait_for_timeout(600)
                pg.fill('input[name="email"]', email)
                pg.fill('input[name="password"]', password)
                pg.click('button[type="submit"]'); pg.wait_for_timeout(2500)
                pg.goto(f"{WEB}/public/jobs/{slug}", wait_until="networkidle"); pg.wait_for_timeout(1200)
                save(folder, name, pg.screenshot(full_page=True))
                ctx.close()

            shot_as(CAND, PW, "sprint-10-public-links", "03-public-apply-candidate.png")
            shot_as(ADMIN_EMAIL, ADMIN_PW, "sprint-10-public-links", "05-public-apply-blocked-admin.png")
            browser.close()
        print("Extra screenshots captured.")
    finally:
        vite.terminate()
        try:
            vite.wait(timeout=10)
        except Exception:
            vite.kill()


if __name__ == "__main__":
    main()
