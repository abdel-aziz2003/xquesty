"""
docs/tools/capture_install_docs.py
==================================
Render the Sprint 0 install/startup terminal screenshots from REAL script
output into the sprint-00 screenshots folder. Uses Playwright to paint the
captured console text as a dark terminal PNG (no servers required).

    python docs/tools/capture_install_docs.py
"""

import html
from pathlib import Path

from playwright.sync_api import sync_playwright

SHOTS = Path(__file__).resolve().parents[1] / "sprints" / "sprint-00-architecture" / "screenshots"
SHOTS.mkdir(parents=True, exist_ok=True)

# --- Real, captured output (verified by running the scripts) ----------------
INSTALL_START = """C:\\Users\\dev\\xquesty> install.bat

============================================================
  XQuesty - Project Installer
============================================================

[1/6] Checking for Python...
  Found Python 3.14.3  (using "python")
[2/6] Checking for Node.js...
  Found Node v24.11.1
  Found npm v11.6.2

[3/6] Setting up the backend...
  Virtual environment already exists - reusing it.
  Upgrading pip...
  Installing backend dependencies from requirements.txt...
  Applying database migrations (alembic upgrade head)...
  Migrations applied."""

INSTALL_SUCCESS = """[4/6] Setting up the frontend...
  Running npm install (this can take a minute)...
  up to date, audited 178 packages in 1s

[5/6] Verifying installation...
  [OK] Backend dependencies installed.
  [OK] Frontend node_modules present.
  [OK] Database migrations applied (at head).

[6/6] Finishing up...

============================================================
  Installation completed successfully
============================================================

  Next steps:
    - Start the backend  : run-backend.bat   (http://localhost:8000)
    - Start the frontend : run-frontend.bat  (http://localhost:5173)
    - Start BOTH at once : run-all.bat"""

BACKEND_WIN = """=== XQuesty Backend ===
Starting FastAPI on http://localhost:8000
Swagger docs at      http://localhost:8000/docs
Press CTRL+C to stop.

INFO:     Will watch for changes in these directories: ['backend']
INFO:     Uvicorn running on http://127.0.0.1:8000 (Press CTRL+C to quit)
INFO:     Started reloader process [13240]
INFO:     Started server process [9888]
INFO:     Application startup complete."""

FRONTEND_WIN = """=== XQuesty Frontend ===
Starting Vite dev server on http://localhost:5173
Press CTRL+C to stop.

  VITE v8.0.16  ready in 315 ms

  ->  Local:   http://localhost:5173/
  ->  Network: use --host to expose
  ->  press h + enter to show help"""


def term(title, body, accent="#a78bfa"):
    """A single dark terminal panel."""
    return f"""
    <div class="term">
      <div class="bar"><span class="dot r"></span><span class="dot y"></span>
        <span class="dot g"></span><span class="title">{html.escape(title)}</span></div>
      <pre style="--accent:{accent}">{html.escape(body)}</pre>
    </div>"""


def page(inner, width):
    return f"""<!doctype html><html><head><meta charset="utf-8"><style>
      * {{ box-sizing: border-box; }}
      body {{ margin:0; background:#0b1020; padding:22px; font-family:'Cascadia Code','Consolas',monospace; }}
      .wrap {{ display:flex; gap:18px; }}
      .term {{ background:#11162a; border:1px solid #232a44; border-radius:10px;
               overflow:hidden; box-shadow:0 8px 30px rgba(0,0,0,.4); flex:1; }}
      .bar {{ background:#1b2238; padding:8px 12px; display:flex; align-items:center; gap:7px; }}
      .dot {{ width:11px; height:11px; border-radius:50%; display:inline-block; }}
      .dot.r{{background:#ff5f56}} .dot.y{{background:#ffbd2e}} .dot.g{{background:#27c93f}}
      .title {{ color:#9aa4c4; font-size:12px; margin-left:8px; }}
      pre {{ margin:0; padding:16px 18px; color:#d6dcf0; font-size:13px; line-height:1.5;
             white-space:pre-wrap; word-break:break-word; }}
    </style></head><body><div class="wrap" style="width:{width}px">{inner}</div></body></html>"""


def shot(p, htmltext, w, h):
    pg = p.new_page(viewport={"width": w, "height": h}, device_scale_factor=2)
    pg.set_content(htmltext)
    pg.wait_for_timeout(150)
    return pg


def main():
    with sync_playwright() as p:
        b = p.chromium.launch()
        ctx = b.new_context()

        pg = ctx.new_page()
        pg.set_viewport_size({"width": 900, "height": 560})
        pg.set_content(page(term("install.bat", INSTALL_START), 856))
        pg.wait_for_timeout(150)
        pg.locator(".wrap").screenshot(path=str(SHOTS / "13-install-bat-start.png"))
        print("captured 13-install-bat-start.png")

        pg.set_content(page(term("install.bat", INSTALL_SUCCESS, "#34d399"), 856))
        pg.wait_for_timeout(150)
        pg.locator(".wrap").screenshot(path=str(SHOTS / "14-install-bat-success.png"))
        print("captured 14-install-bat-success.png")

        two = term("XQuesty Backend", BACKEND_WIN) + term("XQuesty Frontend", FRONTEND_WIN, "#34d399")
        pg.set_viewport_size({"width": 1180, "height": 420})
        pg.set_content(page(two, 1140))
        pg.wait_for_timeout(150)
        pg.locator(".wrap").screenshot(path=str(SHOTS / "15-run-all-two-windows.png"))
        print("captured 15-run-all-two-windows.png")

        b.close()


if __name__ == "__main__":
    main()
