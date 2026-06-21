# XQuesty — Development Guide

Welcome! This is the hands-on guide for running and developing **XQuesty**, an
intelligent recruitment platform. It is written for a student developer working
on **Windows 11**. Every command below is given for **PowerShell** (the default
terminal in Windows Terminal / VS Code) unless it explicitly says `cmd`.

> A note before you start: the project lives in a folder whose path contains a
> space — `...\xquesty project\xquesty`. Spaces in paths trip up a lot of
> Windows tooling, so whenever you type a path by hand, **wrap it in double
> quotes**. We will remind you of this where it matters.

The stack at a glance:

| Layer     | Technology                | Default URL              |
|-----------|---------------------------|--------------------------|
| Backend   | FastAPI (Python 3.12)     | http://localhost:8000    |
| API docs  | Swagger UI (auto)         | http://localhost:8000/docs |
| Frontend  | Vite + React (Node.js)    | http://localhost:5173    |
| Database  | Supabase (PostgreSQL)     | (cloud, via URL)         |

---

## 1. Prerequisites

Install these once. After each install, open a **new** PowerShell window so the
updated `PATH` is picked up, then verify the version.

### Python 3.12 (via the `py` launcher)

Windows ships a Python launcher called `py`. It lets several Python versions
coexist and lets you pick one explicitly with `py -3.12`.

```powershell
py -3.12 --version
```

Expected output: `Python 3.12.x`.

> This machine **also** has Python 3.14 installed as the global default. We
> deliberately do **not** use 3.14 for this project — some packages we depend on
> (for example `psycopg2-binary`) may not have prebuilt wheels for 3.14 yet,
> which causes install failures. Always create the virtual environment with
> `py -3.12`. More on this in section 4.

If `py -3.12 --version` errors with "can't find a default Python", install
Python 3.12 from <https://www.python.org/downloads/> (tick **"Add python.exe to
PATH"** during setup, or just let the `py` launcher manage it).

### Node.js + npm

```powershell
node --version
npm --version
```

Expected: `node` v18 or newer, and `npm` 9 or newer. Install the **LTS** build
from <https://nodejs.org/> if either command is missing.

### A Supabase account

The database is hosted on Supabase (managed PostgreSQL). Create a free account at
<https://supabase.com/>, then create a project. You will copy two connection
strings from it in section 2. Keep the project dashboard open in a browser tab.

### An editor

**VS Code** (<https://code.visualstudio.com/>) is recommended. Helpful
extensions: *Python*, *Pylance*, and *ESLint*.

---

## 2. First-Time Setup

Do these steps **once**, in order. They assume you already have the project
folder on disk.

### Step 1 — Open the project folder

Open the project in VS Code, or `cd` into it from PowerShell. Because the path
contains a space, quote it:

```powershell
cd "C:\Users\BAKA\Desktop\project\xquesty project\xquesty"
```

### Step 2 — Create and activate the backend virtual environment

```powershell
cd backend
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
```

After activation your prompt shows a `(.venv)` prefix. If `Activate.ps1` fails
with a red "cannot be loaded because running scripts is disabled" error, jump to
section 6 — it is a one-time PowerShell setting.

### Step 3 — Install backend dependencies

With the venv active (you see `(.venv)`):

```powershell
pip install -r requirements.txt
```

This pulls in FastAPI, Uvicorn, the database driver, Alembic, and friends.

### Step 4 — Install frontend dependencies

Open a **second** PowerShell tab/window (leave the backend one alone):

```powershell
cd "C:\Users\BAKA\Desktop\project\xquesty project\xquesty\frontend"
npm install
```

This creates `node_modules\` (which is gitignored — never commit it).

### Step 5 — Create the backend `.env` file

The repo ships a template called `.env.example`. Copy it to a real `.env`:

```powershell
cd "C:\Users\BAKA\Desktop\project\xquesty project\xquesty\backend"
Copy-Item .env.example .env
```

Now open `backend\.env` and fill in three values:

- `DATABASE_URL` — the Supabase **transaction pooler** string (port **6543**).
- `DIRECT_URL` — the Supabase **direct** string (port **5432**).
- `SECRET_KEY` — generate one (see section 5).

Where to find the Supabase strings: in your Supabase project, go to
**Project Settings → Database → Connection string**. The *Transaction pooler*
URI ends in `:6543`; the *Direct connection* URI ends in `:5432`. Section 5
explains why we need both.

### Step 6 — Create the frontend `.env` file

```powershell
cd "C:\Users\BAKA\Desktop\project\xquesty project\xquesty\frontend"
Copy-Item .env.example .env
```

Open `frontend\.env` and set:

```env
VITE_API_BASE_URL=http://localhost:8000
```

### Step 7 — Smoke test

Run the app (next section) and open <http://localhost:8000/docs>. If Swagger UI
loads, the backend is wired up correctly.

---

## 3. Running the App

There are three ways to run XQuesty. Pick whichever fits your moment.

### Way A — One-click `.bat` scripts (recommended)

At the **project root** there are three batch files:

| Script              | What it does                                              |
|---------------------|----------------------------------------------------------|
| `run-backend.bat`   | Activates the venv and starts the FastAPI/Uvicorn server |
| `run-frontend.bat`  | Runs `npm run dev` for the Vite frontend                 |
| `run-all.bat`       | Opens **both** of the above, each in its own window       |

Double-click `run-all.bat` in File Explorer, or from PowerShell:

```powershell
cd "C:\Users\BAKA\Desktop\project\xquesty project\xquesty"
.\run-all.bat
```

`run-all.bat` opens two separate console windows — one for the backend, one for
the frontend — so you can read each log stream independently. Close a window to
stop that server.

### Way B — Manual PowerShell commands

Useful when you want to pass extra flags or watch a single log.

**Backend** (terminal 1):

```powershell
cd "C:\Users\BAKA\Desktop\project\xquesty project\xquesty\backend"
.\.venv\Scripts\Activate.ps1
uvicorn app.main:app --reload --port 8000
```

`--reload` auto-restarts the server when you edit a `.py` file.

**Frontend** (terminal 2):

```powershell
cd "C:\Users\BAKA\Desktop\project\xquesty project\xquesty\frontend"
npm run dev
```

### URLs to open

| What            | URL                            |
|-----------------|--------------------------------|
| Frontend (app)  | http://localhost:5173          |
| Backend (API)   | http://localhost:8000          |
| Swagger / API docs | http://localhost:8000/docs  |
| ReDoc (alt docs)| http://localhost:8000/redoc    |

To stop a manually-run server, click its terminal and press **Ctrl+C**.

---

## 4. The Virtual Environment Explained

### What is a venv?

A **virtual environment** is a private, project-local copy of Python plus its own
isolated set of installed packages. It lives in `backend\.venv`. Instead of
installing FastAPI globally (where it could clash with other projects), we
install it *inside* the venv. Each project gets exactly the package versions it
needs, and nothing leaks between projects.

When the venv is **active**, typing `python` or `pip` uses the venv's copies, not
the system-wide ones.

### Why Python 3.12 and not 3.14?

This computer's global default is Python **3.14**, but we build the venv with
**3.12** on purpose:

- Some dependencies (for example `psycopg2-binary`) ship **prebuilt wheels** only
  for certain Python versions. A wheel is a ready-to-install binary; without one,
  `pip` tries to *compile from source*, which on Windows usually fails unless you
  have a full C build toolchain.
- 3.12 has mature wheels for our whole dependency set; 3.14 may not yet.

So we pin the interpreter at creation time with `py -3.12 -m venv .venv`. The
venv "remembers" 3.12 forever, even though `python` outside the venv is 3.14.

### Activating and deactivating

```powershell
# activate (PowerShell)
.\.venv\Scripts\Activate.ps1

# ...you see (.venv) in the prompt and can run pip / uvicorn ...

# deactivate
deactivate
```

In **cmd.exe** instead of PowerShell, use `.venv\Scripts\activate.bat`.

### Recreating the venv from scratch

If the venv gets corrupted or you upgraded Python, delete and rebuild it:

```powershell
cd "C:\Users\BAKA\Desktop\project\xquesty project\xquesty\backend"
deactivate                       # if currently active; ignore error if not
Remove-Item -Recurse -Force .venv
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

The `.venv\` folder is gitignored — it is regenerated locally and never committed.

---

## 5. Environment Variables

### `.env` vs `.env.example`

- **`.env.example`** is a committed template. It lists every variable name with
  placeholder or empty values, so a new developer knows what to fill in.
- **`.env`** is your real, secret-bearing file. It is **gitignored** and must
  **never** be committed. You create it by copying the example (section 2).

### The two Supabase URLs

Supabase gives several connection strings; XQuesty uses two:

| Variable        | Port  | Used by                         | Why                                                                 |
|-----------------|-------|----------------------------------|---------------------------------------------------------------------|
| `DATABASE_URL`  | 6543  | The running FastAPI app          | The **transaction pooler** handles many short-lived app connections |
| `DIRECT_URL`    | 5432  | Alembic migrations               | A **direct** connection is needed for schema changes / migrations   |

In short: the app talks through the pooler (efficient under load); Alembic needs
the direct line because migrations don't play well with a transaction pooler.

### Generating `SECRET_KEY`

The backend signs tokens with a secret. Generate a strong random one (run inside
the venv, or with `py -3.12`):

```powershell
python -c "import secrets; print(secrets.token_hex(32))"
```

Copy the printed value into `SECRET_KEY=` in `backend\.env`. Use a **different**
secret for every environment, and never reuse the example value.

### The Vite `VITE_` prefix rule

Vite only exposes environment variables to the browser bundle if their name
starts with **`VITE_`**. That is why the frontend variable is named
`VITE_API_BASE_URL` and not `API_BASE_URL`. Anything without the prefix stays
private to the build process and will be `undefined` in your React code.

### Never commit secrets

`.env` files are in `.gitignore`. Before any commit, double-check `git status`
does not list a `.env`. If a secret ever lands in git history, rotate it
immediately (generate a new `SECRET_KEY`, regenerate Supabase credentials).

---

## 6. PowerShell Gotchas on Windows

### Execution policy blocks `Activate.ps1`

By default PowerShell refuses to run unsigned scripts, so `Activate.ps1` errors
with *"... cannot be loaded because running scripts is disabled on this system."*
Fix it **once** for your user account:

```powershell
Set-ExecutionPolicy -Scope CurrentUser RemoteSigned
```

`RemoteSigned` allows local scripts (like the venv activator) to run while still
blocking unsigned scripts downloaded from the internet. This is safe and only
affects your user.

**Fallback if you can't change the policy:** use cmd instead of PowerShell —

```cmd
.venv\Scripts\activate.bat
```

— or just use the `.bat` run scripts from section 3, which activate the venv for
you.

### Paths with spaces need quotes

Our path contains a space (`xquesty project`). Unquoted, PowerShell reads it as
two arguments and fails. Always quote:

```powershell
cd "C:\Users\BAKA\Desktop\project\xquesty project\xquesty\backend"   # correct
cd C:\Users\BAKA\Desktop\project\xquesty project\xquesty\backend     # WRONG
```

### `.\` prefix to run a script in the current folder

PowerShell won't run `Activate.ps1` or `run-all.bat` by bare name — prefix with
`.\` so it knows you mean "the file here":

```powershell
.\run-all.bat
.\.venv\Scripts\Activate.ps1
```

---

## 7. Database Migrations (from Sprint 1)

We use **Alembic** to evolve the database schema in version-controlled steps.
You will **not** need this in Sprint 0 — it is introduced from Sprint 1 onward —
but here is the mental model so it isn't a surprise.

### The workflow

1. **Edit a model.** Change a SQLAlchemy model in the backend (add a column,
   a table, etc.).
2. **Autogenerate a migration.** Alembic diffs your models against the live
   database and writes a migration script:

   ```powershell
   cd "C:\Users\BAKA\Desktop\project\xquesty project\xquesty\backend"
   .\.venv\Scripts\Activate.ps1
   alembic revision --autogenerate -m "add candidate table"
   ```

3. **Review the generated script.** Open the new file in `alembic/versions\`.
   Autogenerate is helpful but not perfect — read it, make sure it does exactly
   what you intended (correct columns, no accidental drops).
4. **Apply it.** Upgrade the database to the latest revision:

   ```powershell
   alembic upgrade head
   ```

Run all Alembic commands **from `backend\`** with the **venv active**. Alembic
connects using `DIRECT_URL` (port 5432), not the pooler — see section 5.

To undo the last migration: `alembic downgrade -1`.

---

## 8. Working with Git

The repository is **not initialized yet**. When you are ready to start tracking:

```powershell
cd "C:\Users\BAKA\Desktop\project\xquesty project\xquesty"
git init
git add .
git commit -m "Initial commit: Sprint 0 scaffold"
```

### What `.gitignore` protects

The project's `.gitignore` keeps these **out** of version control:

- `backend\.env` and `frontend\.env` — secrets.
- `backend\.venv\` — the virtual environment (regenerated locally).
- `frontend\node_modules\` — installed npm packages (regenerated by `npm install`).
- build artifacts, `__pycache__\`, editor cruft, etc.

Run `git status` before committing and confirm none of the above appear.

### Commit hygiene

- Commit small, logical units of work with a clear message.
- Never commit `.env`, `.venv`, or `node_modules` (the `.gitignore` should stop
  you, but verify).
- Don't commit generated PDFs unless the team agreed to track them.

---

## 9. Regenerating Sprint PDFs

Each sprint's documentation is written in Markdown under `docs\`. A PDF is
produced from it with a build script that uses **xhtml2pdf**.

```powershell
cd "C:\Users\BAKA\Desktop\project\xquesty project\xquesty"
.\backend\.venv\Scripts\Activate.ps1     # xhtml2pdf lives in the venv
python docs\tools\build_pdf.py 0
```

The trailing `0` selects **Sprint 0**; pass `1` for Sprint 1, and so on. The
generated PDF is written next to the sprint's docs in the `docs\` tree (check the
script's output line for the exact path).

**Screenshot placeholders:** the Markdown may include placeholder image
references for screenshots you have not captured yet. Take the screenshot, drop
it into the docs images folder under the expected filename, then re-run
`build_pdf.py` to embed it.

---

## 10. Common Problems & Fixes

| Symptom                                                        | Likely cause                                                                 | Fix                                                                                                  |
|---------------------------------------------------------------|------------------------------------------------------------------------------|------------------------------------------------------------------------------------------------------|
| `ModuleNotFoundError: No module named 'app'`                  | Uvicorn run from the wrong folder, or venv not active                        | `cd` into `backend\`, activate `.venv`, then `uvicorn app.main:app --reload --port 8000`             |
| `[Errno 10048] address already in use` / port already in use  | Another process holds port 8000 (or 5173)                                    | Change the port (`--port 8001`) **or** kill it: `Get-NetTCPConnection -LocalPort 8000` then `Stop-Process -Id <PID>` |
| CORS error in the browser console                             | Backend isn't allowing the frontend origin                                   | Check `FRONTEND_ORIGIN` / CORS config in the backend points to `http://localhost:5173`              |
| `Activate.ps1 cannot be loaded ... running scripts is disabled`| PowerShell execution policy                                                  | `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned` (section 6), or use `activate.bat` in cmd     |
| `psql` / `psycopg2` connection refused or timeout             | Wrong URL, or IPv6 issue on the direct (5432) connection                     | Verify the URLs in `.env`; prefer the **session/transaction pooler** (6543) for the app; double-check host/password |
| `pip install` fails compiling a package                       | venv built with Python 3.14 (no wheels)                                      | Recreate the venv with `py -3.12` (section 4)                                                        |
| Frontend can't reach the API / requests `undefined`           | `VITE_API_BASE_URL` missing or not `VITE_`-prefixed; frontend not restarted  | Set `VITE_API_BASE_URL` in `frontend\.env`, then restart `npm run dev`                               |
| `cd` fails with "positional parameter" error                  | Unquoted path containing a space                                             | Wrap the path in double quotes (section 6)                                                            |

---

## 11. Daily Workflow Checklist

A quick routine for starting a coding session:

1. Open the project folder in VS Code.
2. `git pull` (once the repo is shared) to get the latest changes.
3. Make sure `backend\.env` and `frontend\.env` exist and are filled in.
4. Start everything: double-click `run-all.bat` (or run backend + frontend
   manually in two terminals).
5. Open <http://localhost:5173> (app) and <http://localhost:8000/docs> (API).
6. Code. The backend reloads on save (`--reload`); the frontend hot-reloads via
   Vite.
7. If you changed a model (Sprint 1+): `alembic revision --autogenerate -m "..."`,
   **review** the script, then `alembic upgrade head`.
8. Before committing: `git status` — confirm no `.env`, `.venv`, or
   `node_modules`. Then `git add` / `git commit` in small, clear units.
9. Stop the servers (Ctrl+C, or close the `.bat` windows) when you're done.

Happy building! When in doubt, re-read sections 4 (venv) and 6 (PowerShell) —
most early-stage Windows pain comes from those two.
