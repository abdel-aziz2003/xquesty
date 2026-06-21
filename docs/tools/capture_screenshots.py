"""
docs/tools/capture_screenshots.py
=================================
Automatically generate every Sprint 0 screenshot — no manual snipping.

Two capture techniques are used:

  * Terminal-style images (01, 02, 03, 07) are rendered with Pillow from REAL
    command output and REAL server start-up logs. We draw them on a dark
    "terminal" canvas using the Consolas monospaced font (which, unlike the
    PDF fonts, renders the box-drawing characters in the folder tree).

  * Browser images (04, 05, 06) are captured with Playwright (headless
    Chromium) against LIVE local servers. This script starts the FastAPI
    backend and the Vite frontend itself, waits until they answer, takes the
    shots, then shuts both servers down again.

Usage
-----
    python docs/tools/capture_screenshots.py          # sprint 0 (default)

Prerequisites
-------------
    pip install playwright pillow
    playwright install chromium

IMPORTANT: make sure nothing else is already using ports 8000 / 5173 before
running (close any windows opened by run-all.bat).
"""

import os
import re
import subprocess
import time
import urllib.request
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

# --- Paths --------------------------------------------------------------
TOOLS_DIR = Path(__file__).resolve().parent          # docs/tools
DOCS_DIR = TOOLS_DIR.parent                          # docs
ROOT = DOCS_DIR.parent                               # project root
BACKEND = ROOT / "backend"
FRONTEND = ROOT / "frontend"
SCREENSHOTS = DOCS_DIR / "sprints" / "sprint-00-architecture" / "screenshots"
VENV_PY = BACKEND / ".venv" / "Scripts" / "python.exe"

BACKEND_URL = "http://localhost:8000"
FRONTEND_URL = "http://localhost:5173"

# Folders we never want to show in the project-structure tree.
TREE_EXCLUDE = {".venv", "node_modules", "__pycache__", ".git", ".claude",
                ".pytest_cache", "dist"}

ANSI = re.compile(r"\x1b\[[0-9;?]*[a-zA-Z]")


# --- Terminal-image rendering ------------------------------------------
def _mono(size: int) -> ImageFont.FreeTypeFont:
    """Load a monospaced font (Consolas first, then Courier New, then default)."""
    for path in (r"C:\Windows\Fonts\consola.ttf", r"C:\Windows\Fonts\cour.ttf"):
        try:
            return ImageFont.truetype(path, size)
        except OSError:
            continue
    return ImageFont.load_default()


def make_terminal_image(title: str, body: str) -> Image.Image:
    """Render `body` text onto a dark terminal-style window and return it."""
    font = _mono(16)
    title_font = _mono(15)
    pad, line_h, title_h = 16, 22, 34

    lines = body.replace("\r", "").rstrip("\n").split("\n") or [""]

    measure = ImageDraw.Draw(Image.new("RGB", (10, 10)))
    text_w = max((measure.textlength(ln, font=font) for ln in lines), default=0)
    width = int(max(text_w, measure.textlength(title, font=title_font)) + pad * 2)
    width = max(width, 700)
    height = title_h + pad + line_h * len(lines) + pad

    img = Image.new("RGB", (width, height), (30, 30, 30))
    draw = ImageDraw.Draw(img)

    # Title bar with the three "traffic-light" dots.
    draw.rectangle([0, 0, width, title_h], fill=(58, 58, 58))
    for i, colour in enumerate([(255, 95, 86), (255, 189, 46), (39, 201, 63)]):
        x = 16 + i * 20
        draw.ellipse([x, 11, x + 12, 23], fill=colour)
    draw.text((84, 8), title, font=title_font, fill=(225, 225, 225))

    y = title_h + pad
    for ln in lines:
        draw.text((pad, y), ln, font=font, fill=(212, 212, 212))
        y += line_h
    return img


def save_image(img: Image.Image, name: str) -> Path:
    out = SCREENSHOTS / name
    img.save(out)
    print(f"  saved {name}  ({img.width}x{img.height})")
    return out


def compose_vertical(top: Image.Image, bottom: Image.Image, name: str) -> Path:
    """Stack two terminal panels into one image (used for run-all)."""
    pad = 14
    width = max(top.width, bottom.width) + pad * 2
    height = top.height + bottom.height + pad * 3
    canvas = Image.new("RGB", (width, height), (18, 18, 18))
    canvas.paste(top, (pad, pad))
    canvas.paste(bottom, (pad, pad * 2 + top.height))
    return save_image(canvas, name)


# --- Helpers ------------------------------------------------------------
def run_capture(cmd: list) -> str:
    """Run a command and return combined stdout+stderr as text."""
    res = subprocess.run(cmd, capture_output=True, text=True)
    return (res.stdout or "") + (res.stderr or "")


def build_tree(base: Path, prefix: str = "") -> list:
    """Return ASCII-tree lines for `base`, skipping heavy/irrelevant folders."""
    entries = sorted(
        [e for e in base.iterdir() if e.name not in TREE_EXCLUDE],
        key=lambda e: (e.is_file(), e.name.lower()),
    )
    lines = []
    for i, entry in enumerate(entries):
        last = i == len(entries) - 1
        lines.append(f"{prefix}{'└── ' if last else '├── '}{entry.name}"
                     f"{'/' if entry.is_dir() else ''}")
        if entry.is_dir():
            lines.extend(build_tree(entry, prefix + ("    " if last else "│   ")))
    return lines


def clean_log(text: str, max_lines: int = 14) -> str:
    """Strip ANSI codes / blank lines and keep the first informative lines."""
    text = ANSI.sub("", text).replace("\r", "")
    lines = [ln for ln in text.split("\n") if ln.strip()]
    return "\n".join(lines[:max_lines]) if lines else "(no output captured)"


def wait_for(url: str, timeout: int = 90) -> bool:
    """Poll `url` until it answers HTTP 200 or we time out."""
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


# --- Server management --------------------------------------------------
def start_backend(log_path: Path):
    fh = open(log_path, "w", encoding="utf-8", errors="replace")
    proc = subprocess.Popen(
        [str(VENV_PY), "-m", "uvicorn", "app.main:app", "--port", "8000"],
        cwd=str(BACKEND), stdout=fh, stderr=subprocess.STDOUT,
    )
    return proc, fh


def start_frontend(log_path: Path):
    fh = open(log_path, "w", encoding="utf-8", errors="replace")
    npm = "npm.cmd" if os.name == "nt" else "npm"
    proc = subprocess.Popen(
        [npm, "run", "dev", "--", "--port", "5173", "--strictPort"],
        cwd=str(FRONTEND), stdout=fh, stderr=subprocess.STDOUT,
    )
    return proc, fh


def stop(proc) -> None:
    if proc is None:
        return
    proc.terminate()
    try:
        proc.wait(timeout=10)
    except Exception:
        proc.kill()


# --- Browser capture ----------------------------------------------------
def capture_browser() -> None:
    from playwright.sync_api import sync_playwright

    with sync_playwright() as pw:
        browser = pw.chromium.launch()
        page = browser.new_page(viewport={"width": 1280, "height": 800})

        # 04 — backend /health JSON
        page.goto(f"{BACKEND_URL}/health", wait_until="networkidle")
        save_path = SCREENSHOTS / "04-backend-health.png"
        page.screenshot(path=str(save_path))
        print("  saved 04-backend-health.png  (Playwright)")

        # 05 — Swagger UI (full page so all endpoints are visible)
        page.goto(f"{BACKEND_URL}/docs", wait_until="networkidle")
        try:
            page.wait_for_selector("text=XQuesty API", timeout=15000)
        except Exception:
            pass
        page.screenshot(path=str(SCREENSHOTS / "05-swagger-docs.png"), full_page=True)
        print("  saved 05-swagger-docs.png  (Playwright)")

        # 06 — frontend home page (wait for the backend-status to resolve)
        page.goto(FRONTEND_URL, wait_until="networkidle")
        try:
            page.wait_for_selector("text=online", timeout=10000)
        except Exception:
            pass  # still capture, even if backend status didn't flip
        page.screenshot(path=str(SCREENSHOTS / "06-frontend-home.png"))
        print("  saved 06-frontend-home.png  (Playwright)")

        browser.close()


# --- Orchestration ------------------------------------------------------
def main() -> None:
    SCREENSHOTS.mkdir(parents=True, exist_ok=True)
    print(f"Capturing screenshots into: {SCREENSHOTS}")

    # ---- Terminal images that need no server ----
    print("\n[1/3] Terminal images (project / venv / deps)")
    tree = "\n".join(["xquesty/"] + build_tree(ROOT))
    save_image(make_terminal_image("xquesty - project structure", tree),
               "01-project-structure.png")

    version = run_capture([str(VENV_PY), "--version"]).strip()
    save_image(
        make_terminal_image("backend\\.venv - Python version",
                            f"PS> .venv\\Scripts\\python.exe --version\n{version}"),
        "02-venv-created.png",
    )

    deps = run_capture([str(VENV_PY), "-m", "pip", "list"])
    save_image(make_terminal_image("backend\\.venv - pip list", deps),
               "03-backend-deps-installed.png")

    # ---- Start servers for the live captures ----
    print("\n[2/3] Starting servers (uvicorn + vite)")
    if is_up(f"{BACKEND_URL}/health") or is_up(FRONTEND_URL):
        raise SystemExit("Port 8000 or 5173 is already in use. Close any running "
                         "servers (e.g. run-all.bat windows) and try again.")

    blog, flog = TOOLS_DIR / "_backend.log", TOOLS_DIR / "_frontend.log"
    bproc, bfh = start_backend(blog)
    fproc, ffh = start_frontend(flog)
    try:
        backend_ok = wait_for(f"{BACKEND_URL}/health", timeout=60)
        frontend_ok = wait_for(FRONTEND_URL, timeout=120)
        print(f"  backend ready: {backend_ok} | frontend ready: {frontend_ok}")
        if not (backend_ok and frontend_ok):
            raise SystemExit("A server failed to start; see logs above.")

        # 07 — render the two real start-up logs as a run-all view
        bfh.flush(); ffh.flush()
        back_txt = clean_log(blog.read_text(encoding="utf-8", errors="replace"))
        front_txt = clean_log(flog.read_text(encoding="utf-8", errors="replace"))
        compose_vertical(
            make_terminal_image("XQuesty Backend  -  uvicorn :8000", back_txt),
            make_terminal_image("XQuesty Frontend -  vite :5173", front_txt),
            "07-run-all-working.png",
        )

        # 04 / 05 / 06 — browser captures
        print("\n[3/3] Browser captures (Playwright / Chromium)")
        capture_browser()
    finally:
        print("\nStopping servers...")
        stop(fproc); stop(bproc)
        bfh.close(); ffh.close()
        for log in (blog, flog):
            try:
                log.unlink()
            except OSError:
                pass

    print("\nAll screenshots generated. Next: python docs/tools/build_pdf.py 0")


if __name__ == "__main__":
    main()
