# XQuesty — Automated Screenshot System

XQuesty's sprint PDFs include screenshots as evidence. Instead of capturing
them by hand, we generate them **automatically** with one command. This page
explains how it works, how to regenerate them, and how they end up in the PDF.

---

## TL;DR

```powershell
# 1) generate all screenshots (starts/stops the servers for you)
backend\.venv\Scripts\python.exe docs\tools\capture_screenshots.py

# 2) rebuild the PDF so the new images are embedded
backend\.venv\Scripts\python.exe docs\tools\build_pdf.py 0
```

Output images land in `docs/sprints/sprint-00-architecture/screenshots/`.

---

## The tools

| Tool | Job |
|------|-----|
| `docs/tools/capture_screenshots.py` | Sprint 0 terminal + browser screenshots |
| `docs/tools/capture_screenshots_sprint01.py` | Sprint 1 landing-page screenshots |
| `docs/tools/capture_screenshots_sprint02.py` | Sprint 2 auth-flow screenshots |
| `docs/tools/capture_code_screenshots.py` | **MVC code screenshots** — renders the actual Model/View/Controller source files to line-numbered PNGs |
| `docs/tools/build_pdf.py` | Embeds existing screenshots (or `[SCREENSHOT PENDING]` placeholders) into the PDF |

### MVC code screenshots

`capture_code_screenshots.py` renders source files (e.g. `models/user.py`,
`routers/auth.py`, `AuthContext.jsx`) directly to PNGs with Pillow, each tagged
with its MVC role in the title bar. These feed the **MVC chapter** of every
sprint PDF. Because they are rendered from the real files, they never drift from
the code. Run it with no servers required:

```powershell
backend\.venv\Scripts\python.exe docs\tools\capture_code_screenshots.py
```

Live screenshots that genuinely need an external surface (the Supabase `users`
table, for example) are left as `[SCREENSHOT PENDING]` until captured by hand.

### Dependencies
```powershell
pip install playwright pillow markdown xhtml2pdf
playwright install chromium
```
(These are already installed in `backend/.venv`. A convenience list lives in
`docs/tools/requirements.txt`.)

---

## How `capture_screenshots.py` works

It uses **two different techniques**, because some screenshots are terminal
output and some are web pages.

### A) Terminal-style images — Pillow (01, 02, 03, 07)
For shots that are really *text*, we don't photograph a real console. We:
1. Run the actual command (e.g. `python --version`, `pip list`) and capture its
   real output — or, for the project tree, walk the folders in Python.
2. Draw that text onto a dark "terminal window" canvas (title bar + traffic
   lights) using the **Consolas** monospaced font with Pillow.

Why Consolas? It contains the box-drawing glyphs (`├ └ │ ─`) used by the folder
tree, so `01-project-structure.png` looks like a real terminal. (The PDF's own
fonts can't draw those — see `build_pdf.py`'s sanitizer.)

`07-run-all-working.png` is special: the script starts the real backend and
frontend, captures each server's **actual start-up log**, strips the colour
codes, and stacks the two logs into one image — exactly what you'd see in the
two windows that `run-all.bat` opens.

### B) Browser images — Playwright + Chromium (04, 05, 06)
For real web pages we drive a headless Chromium browser:
1. The script **starts** the FastAPI backend (`uvicorn`, port 8000) and the
   Vite frontend (port 5173) as subprocesses, writing their logs to temp files.
2. It **waits** until each answers HTTP 200 (`/health` and the Vite page).
3. Playwright navigates to each URL and calls `page.screenshot(...)`:
   - `04-backend-health.png` → `http://localhost:8000/health`
   - `05-swagger-docs.png` → `http://localhost:8000/docs` (full page)
   - `06-frontend-home.png` → `http://localhost:5173` (waits for the
     "Backend status: online" text before shooting)
4. It **stops** both servers and deletes the temp logs.

```
capture_screenshots.py
  ├─ Pillow ──────────► 01, 02, 03  (commands / tree -> image)
  ├─ start servers ───► 07          (real start-up logs -> image)
  └─ Playwright ──────► 04, 05, 06  (live pages -> image)
```

> ⚠️ Make sure ports **8000** and **5173** are free first (close any
> `run-all.bat` windows). The script refuses to run if they're already in use,
> so it never collides with a server you started yourself.

---

## How screenshots get embedded — `build_pdf.py`

When building a sprint PDF, every Markdown image reference of the form
`![caption](screenshots/NN-name.png)` is processed:

- **If the file exists** → it is embedded as a figure with its caption:
  ```html
  <div class="shot"><img src="screenshots/NN-name.png"/><div class="caption">caption</div></div>
  ```
- **If the file is missing** → a placeholder is drawn instead:
  ```
  [SCREENSHOT PENDING]
  screenshots/NN-name.png
  ```

This means the PDF is always valid: it shows real images where they exist and
honest placeholders where they don't. Re-running `capture_screenshots.py` then
`build_pdf.py 0` turns every placeholder into a real image.

A `link_callback` tells xhtml2pdf where `screenshots/...` lives on disk so the
images resolve correctly regardless of the current working directory.

---

## Regenerating after code changes

Whenever you change the UI, the structure, or the dependencies:

```powershell
backend\.venv\Scripts\python.exe docs\tools\capture_screenshots.py
backend\.venv\Scripts\python.exe docs\tools\build_pdf.py 0
```

The screenshots and the PDF are now back in sync with reality.

---

## Adapting to future sprints

`capture_screenshots.py` currently targets Sprint 0's seven shots. For a new
sprint you would add capture steps (new pages/endpoints) and point the output
at that sprint's `screenshots/` folder. The embedding logic in `build_pdf.py`
already works for any sprint — it just looks for the images referenced by that
sprint's Markdown.
