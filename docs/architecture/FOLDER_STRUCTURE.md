# XQuesty — Folder Structure

This document is a guided tour of the XQuesty project's folders and files. XQuesty is an intelligent recruitment platform, and it is being built sprint by sprint as a learning project. The goal here is not just to list folders, but to explain **what each one is**, **why it exists**, and **what goes inside it** — so that when you sit down to add a feature, you already know where your code belongs.

Read this once from top to bottom, then keep it open as a map while you work.

---

## 1. Overview

XQuesty is organized as a **monorepo**. A monorepo ("mono" = one, "repo" = repository) means that everything the project needs lives inside a single root folder and a single version-control history. We do not split the backend, the frontend, and the documentation into three separate repositories — they all sit side by side under one roof:

```
xquesty/
├── backend/    ← the API server (Python / FastAPI)
├── frontend/   ← the web UI (React / Vite)
└── docs/       ← all human-readable documentation
```

Why do it this way for a learning project?

- **One clone, the whole picture.** A new contributor (or future-you) clones one folder and has the entire system: server, client, and the docs that explain them.
- **Changes stay together.** When a sprint changes an API endpoint in `backend/` and the screen that calls it in `frontend/`, both edits land in the same commit. They are never out of sync across repositories.
- **Shared tooling and scripts.** The `.bat` launch scripts at the root can start both halves of the app because they live above both folders.
- **Documentation lives next to the code it describes.** The `docs/` tree evolves in lockstep with the code, sprint by sprint.

The trade-off (worth knowing) is that a monorepo can grow large and mixes two languages — Python and JavaScript — in one place. For a teaching project of this size, the simplicity of "everything in one place" easily wins.

---

## 2. Top-Level Files

These files sit directly inside `xquesty/`, above all three sub-projects. They are the "front door" of the repository.

**`README.md`** — The project's introduction. This is the first file a person reads when they discover the repo (GitHub renders it automatically on the project's home page). It explains what XQuesty is, how to get it running, and points to the deeper docs under `docs/`. Think of it as the welcome mat.

**`.gitignore`** — A list of files and folders that Git must **never** track. It keeps secrets and machine-generated junk out of version control. It ignores things like `.env` (real secrets — passwords, database URLs), `.venv/` (the Python virtual environment), and `node_modules/` (downloaded npm packages). These are either private or can be regenerated, so they should not be committed. This is why you see `.env.example` committed but never `.env`.

**`run-backend.bat`** — A small Windows batch script that starts the FastAPI backend. It activates the Python virtual environment and launches the server (Uvicorn) so you do not have to remember the exact commands every time. Double-click it, and the API is up.

**`run-frontend.bat`** — The frontend equivalent. It starts the Vite development server for the React app, giving you a live-reloading UI in the browser.

**`run-all.bat`** — A convenience script that opens **both** of the above in two separate terminal windows at once. During normal development you need the backend and the frontend running together (the UI talks to the API), so this is the script you will use most often.

---

## 3. The `backend/` Tree

The backend is the **brain** of XQuesty: it serves the API, talks to the database, and holds the business logic. It is a Python application built with **FastAPI**.

```
backend/
├── .env.example          (template for secrets/config)
├── requirements.txt      (Python dependency list)
├── .venv/                (the virtual environment — gitignored)
├── alembic/
│   └── versions/         (database migration files)
└── app/
    ├── __init__.py
    ├── main.py           (FastAPI entry point)
    ├── core/
    │   ├── __init__.py
    │   ├── config.py     (settings loaded from .env)
    │   └── database.py   (DB engine, session, Base, get_db)
    ├── models/           (SQLAlchemy ORM models)
    ├── schemas/          (Pydantic schemas)
    ├── routers/          (API endpoint routers)
    ├── services/         (business logic)
    └── utils/            (small helpers)
```

### Top of the backend

**`.env.example`** — A *template* showing every environment variable the backend expects, with safe placeholder values. It documents keys like `DATABASE_URL`, `DIRECT_URL`, and `SECRET_KEY`. You copy this file to `.env` and fill in the real values. The example is committed so everyone knows *which* variables exist; the real `.env` is gitignored so secrets never leak.

**`requirements.txt`** — The list of Python packages the backend depends on, with their versions. Anyone can recreate the exact environment by running `pip install -r requirements.txt`. The key packages are:
- `fastapi` — the web framework.
- `uvicorn` — the server that actually runs FastAPI.
- `sqlalchemy` — the ORM (lets us write database queries in Python instead of raw SQL).
- `alembic` — the database migration tool.
- `psycopg2-binary` — the PostgreSQL driver (how Python talks to Postgres).
- `pydantic` and `pydantic-settings` — data validation and reading settings from `.env`.

**`.venv/`** — The Python **virtual environment** (Python 3.12). It is an isolated, private copy of Python plus all the installed packages, so this project's dependencies never collide with other projects on your machine. It is large and machine-specific, so it is **gitignored** and rebuilt locally from `requirements.txt`.

### `alembic/` — database migrations

**`alembic/`** holds everything for **Alembic**, the tool that versions your database schema. When you change a model (add a table, add a column), you generate a *migration* — a script that describes that change — and Alembic applies it to the database in order.

**`alembic/versions/`** is where those migration scripts live. Each file is a numbered, timestamped step in the database's history. This folder is empty in Sprint 0 and gets its first files in **Sprint 1**, when the first real database tables are designed.

### `app/` — the application package

`app/` is the actual Python **package** containing all the backend code. Everything below is part of one importable package (that is what the `__init__.py` files mark).

**`app/__init__.py`** — An (often empty) file whose mere presence tells Python "this folder is a package." Without it, `import app.core.config` would not work. You will see one of these in every Python sub-package.

**`app/main.py`** — The **entry point**. This is the file the server runs first. It creates the FastAPI application object, configures **CORS** (the rules that let the frontend's browser call this API from a different port), and defines the two starter endpoints: `GET /` (a hello/root route) and `GET /health` (a simple "I'm alive" check the frontend pings to confirm the backend is reachable). As the app grows, `main.py` will also *include* the routers from `app/routers/`.

### `app/core/` — the foundation

`core/` holds the cross-cutting machinery that the rest of the app builds on top of.

- **`core/config.py`** — Defines a `Settings` object (using `pydantic-settings`) that reads values from `.env` once and exposes them to the whole app as a single source of truth. Need the database URL or secret key anywhere? You import settings from here instead of reading environment variables by hand.
- **`core/database.py`** — Sets up the database plumbing: the SQLAlchemy **engine** (the connection to Postgres), the **`SessionLocal`** factory (used to open a database session per request), the **`Base`** class (every ORM model inherits from it), and the **`get_db`** dependency (a function FastAPI uses to hand each request a database session and clean it up afterward).

### The "homes waiting for code": `models/`, `schemas/`, `routers/`, `services/`, `utils/`

These five folders are **empty in Sprint 0** — and that is intentional. They are *homes waiting for code*. By creating them up front, we declare the shape of the architecture before writing a single feature, so that when code arrives it has an obvious, predictable place to live. This separation follows a clean layered design:

- **`app/models/`** — **SQLAlchemy ORM models.** Each file here defines a database table as a Python class (e.g., a future `User`, `Job`, `Candidate`). These describe *how data is stored*.
- **`app/schemas/`** — **Pydantic schemas.** These define the shape of data coming *in* (request bodies) and going *out* (responses) of the API, with validation. They are separate from models on purpose: what the database stores is not always what you expose to the outside world (you would never send a password hash back in a response).
- **`app/routers/`** — **API endpoint routers.** Each router groups related endpoints (e.g., all `/users/...` routes in one file). `main.py` plugs these routers into the app. This keeps endpoints organized by feature instead of piling them all into `main.py`.
- **`app/services/`** — **Business logic.** The actual rules and operations of the application (e.g., "create a user, hash their password, send a welcome email"). Routers should stay thin and call services; services do the real work. This keeps logic reusable and testable, away from the HTTP layer.
- **`app/utils/`** — **Small, generic helpers** that do not belong to any single feature (e.g., a date formatter, a string slugifier). The catch-all for tiny reusable functions.

Why split logic across so many folders when one file would "work"? Because separation of concerns scales. When the app has fifty endpoints, you will be grateful that data shapes, validation, routing, and business rules each have their own clearly labeled drawer instead of one giant tangled file.

---

## 4. The `frontend/` Tree

The frontend is the **face** of XQuesty: the web pages a user actually sees and clicks. It is a **React 19** application bundled by **Vite** (a fast modern build tool and dev server).

```
frontend/
├── index.html            (HTML shell — the page Vite loads)
├── package.json          (npm scripts + dependencies)
├── vite.config.js        (Vite configuration)
├── eslint.config.js      (linting rules)
├── .env.example          (frontend config template)
├── node_modules/         (downloaded npm packages — gitignored)
├── public/               (static files served as-is)
└── src/
    ├── main.jsx          (React entry point)
    ├── App.jsx           (root component)
    ├── App.css           (Home page styles)
    ├── index.css         (global styles)
    ├── assets/           (images / icons)
    ├── pages/
    │   └── Home.jsx      (landing page)
    ├── components/       (reusable UI pieces)
    └── services/
        └── api.js        (fetch helper to call the backend)
```

### Vite conventions at the top

**`index.html`** — In a Vite project this is the **true entry point of the whole app** (not a file in `src/`). It is a minimal HTML shell with a `<div id="root">` and a `<title>` of "XQuesty", and it loads `/src/main.jsx`. Vite reads this file first, then follows the script tag into your React code.

**`package.json`** — The frontend's manifest. It lists the npm **scripts** (`dev` to start the dev server, `build` to produce a production bundle, `preview` to preview that bundle) and the **dependencies** (React 19, Vite, and friends). It is the JavaScript counterpart to `requirements.txt`.

**`vite.config.js`** — Configuration for Vite: how to build, which plugins to use (the React plugin), dev-server options, and so on.

**`eslint.config.js`** — Rules for **ESLint**, the linter that flags bad or inconsistent JavaScript/JSX before it becomes a bug. It keeps the code style consistent across the team.

**`.env.example`** — The frontend's config template. Its main entry is `VITE_API_BASE_URL=http://localhost:8000`, which tells the UI where the backend lives. Note the `VITE_` prefix: Vite only exposes variables that start with `VITE_` to the browser, on purpose, so you cannot accidentally leak server secrets to the client.

**`node_modules/`** — The folder where npm installs every downloaded package. It is huge and fully reproducible from `package.json`, so it is **gitignored** and recreated with `npm install`.

**`public/`** — Static assets that are served **exactly as-is**, untouched by the build (e.g., `favicon.ico`, robots.txt). Files here are copied straight to the root of the final site. Use this for things that must keep their exact filename and never get bundled.

### `src/` — the application code

`src/` is where all of *your* React code lives.

- **`main.jsx`** — The React **entry point**. It finds the `#root` div in `index.html` and **mounts** the `<App/>` component into it. This is the bridge from raw HTML to the React world.
- **`App.jsx`** — The **root component**, the top of the component tree. Right now it simply renders `<Home/>`. Later it will host routing and shared layout (navigation bars, etc.).
- **`App.css`** — Styles for the Home page / App-level layout.
- **`index.css`** — **Global** styles that apply to the whole document (base fonts, resets, body background).
- **`assets/`** — Images, icons, and other media that are *imported by your code* (as opposed to `public/`, which is served raw). The build tool can optimize and fingerprint these.

#### pages vs components vs services — an important distinction

These three folders under `src/` separate UI by *role*, and understanding the difference is key to writing tidy React:

- **`src/pages/`** — **Whole screens.** Each file is a full page the user navigates to. Right now there is **`Home.jsx`**, the landing page, which displays "XQuesty Frontend running" and pings the backend's `/health` endpoint to prove the two halves are connected. As the app grows you will add `Login.jsx`, `Dashboard.jsx`, and so on.
- **`src/components/`** — **Reusable UI pieces.** Smaller building blocks that pages are assembled from — a button, a card, a navbar, a form field. They are meant to be used in *many* pages. This folder is an empty placeholder for now; the first reusable components appear once pages need them.
- **`src/services/`** — **The bridge to the backend.** Code here talks to the API; it contains no UI. **`api.js`** holds a small `fetch` helper and the function `getApiHealth()`, and it reads `VITE_API_BASE_URL` to know where the backend is. Keeping all network calls here means a page never writes a raw `fetch` itself — it calls a service function, so the API logic stays in one place.

The rule of thumb: **pages** are *where you go*, **components** are *what they are built from*, and **services** are *how they talk to the server*.

---

## 5. The `docs/` Tree

The `docs/` folder holds everything written for humans. Because XQuesty is a learning project, the documentation is a first-class citizen, not an afterthought.

```
docs/
├── README.md
├── architecture/
│   ├── PROJECT_ARCHITECTURE.md
│   ├── DATABASE_ARCHITECTURE.md
│   ├── API_ARCHITECTURE.md
│   ├── FOLDER_STRUCTURE.md      (this file)
│   └── DEVELOPMENT_GUIDE.md
├── tools/
│   └── build_pdf.py
└── sprints/
    └── sprint-00/
        ├── SPRINT_ARCHITECTURE.md
        ├── SPRINT_FOLDER_STRUCTURE.md
        ├── SPRINT_IMPLEMENTATION_PLAN.md
        ├── SPRINT_REPORT.md
        ├── screenshots/
        └── sprint-00.pdf
```

**`docs/README.md`** — The index for the documentation: it explains how the docs are organized and where to start reading.

### `docs/architecture/` — the stable "how it all works" docs

These describe the system as a whole and change slowly. They are the reference you return to again and again:

- **`PROJECT_ARCHITECTURE.md`** — The big-picture design of the whole platform.
- **`DATABASE_ARCHITECTURE.md`** — The data model: tables, relationships, and decisions.
- **`API_ARCHITECTURE.md`** — How the API is structured: routes, conventions, request/response patterns.
- **`FOLDER_STRUCTURE.md`** — This document.
- **`DEVELOPMENT_GUIDE.md`** — How to set up, run, and contribute to the project day to day.

### `docs/tools/` — helper scripts for the docs

- **`build_pdf.py`** — A small Python script that regenerates a sprint's PDF from its Markdown source. It is tooling *for the docs*, which is why it lives here rather than in `backend/`.

### `docs/sprints/` — the time-ordered record

This is the project's **journal**. Each sprint gets its own folder (`sprint-00/`, then `sprint-01/`, and so on), and every sprint folder follows the **same contract** — the same set of files — so the history is consistent and easy to navigate:

- **`SPRINT_ARCHITECTURE.md`** — What was designed/decided in this sprint.
- **`SPRINT_FOLDER_STRUCTURE.md`** — The folder layout as it stood for that sprint.
- **`SPRINT_IMPLEMENTATION_PLAN.md`** — The plan: the tasks intended for the sprint.
- **`SPRINT_REPORT.md`** — The outcome: what actually got done, and lessons learned.
- **`screenshots/`** — Images captured during the sprint (proof the app works).
- **`sprint-00.pdf`** — A bundled PDF of the sprint, generated by `build_pdf.py`.

The split is deliberate: **`architecture/`** answers "how does the system work *now*?" while **`sprints/`** answers "what happened, and when?". Architecture is the current map; sprints are the diary.

---

## 6. Conventions

A few rules keep the project tidy and predictable.

**Naming**
- Python files and folders: lowercase, `snake_case` (`config.py`, `get_db`).
- React components and page files: `PascalCase.jsx` (`Home.jsx`, `App.jsx`).
- Non-component JS helpers: `camelCase.js` (`api.js`).
- Documentation: `UPPER_SNAKE_CASE.md` for architecture/sprint docs (`FOLDER_STRUCTURE.md`).
- Sprint folders: zero-padded (`sprint-00`, `sprint-01`) so they sort correctly.
- Secrets template ends in `.env.example`; the real, gitignored file is `.env`.

**Where new code goes — a handy lookup table**

| If you are adding…                              | Put it in…                          |
| ----------------------------------------------- | ----------------------------------- |
| A new database table                            | `backend/app/models/`               |
| A request/response data shape (validation)      | `backend/app/schemas/`              |
| A new group of API endpoints                    | `backend/app/routers/`              |
| Business logic / app rules                      | `backend/app/services/`             |
| A tiny generic helper (backend)                 | `backend/app/utils/`                |
| App-wide config or DB plumbing                  | `backend/app/core/`                 |
| A database schema change                        | a migration in `alembic/versions/`  |
| A new full screen/page                          | `frontend/src/pages/`               |
| A reusable UI piece (button, card, navbar)      | `frontend/src/components/`          |
| A function that calls the backend API           | `frontend/src/services/`            |
| An imported image or icon                       | `frontend/src/assets/`              |
| A raw, unbundled static file                    | `frontend/public/`                  |
| Reference documentation about the system        | `docs/architecture/`                |
| A record of what happened in a sprint           | `docs/sprints/sprint-XX/`           |

**General rules**
- Never commit `.env`, `.venv/`, or `node_modules/` — they are gitignored for a reason.
- Routers stay thin; real work lives in services.
- The frontend never hardcodes the backend URL — it reads `VITE_API_BASE_URL`.
- All network calls go through `src/services/`, not scattered `fetch` calls in pages.

---

## 7. What Is Intentionally Empty Now — and What Fills It Later

A surprising feature of this project is how many folders start **empty**. This is on purpose: we build the *skeleton* first so the architecture is visible from day one, then flesh it out sprint by sprint. Empty folders are promises about where future code will go.

| Empty folder (Sprint 0)        | What fills it, and when                                                            |
| ------------------------------ | --------------------------------------------------------------------------------- |
| `backend/alembic/versions/`    | First migration files arrive in **Sprint 1**, when the database schema is created. |
| `backend/app/models/`          | ORM models added in **Sprint 1+** as real tables (User, Job, Candidate…) are designed. |
| `backend/app/schemas/`         | Pydantic request/response schemas added alongside the first endpoints (**Sprint 1+**). |
| `backend/app/routers/`         | Real API routers added once features begin (**Sprint 1+**); wired into `main.py`. |
| `backend/app/services/`        | Business logic added as features require rules and operations (**Sprint 1+**).    |
| `backend/app/utils/`           | Helpers added on demand, whenever a small reusable function is needed.             |
| `frontend/src/components/`     | Reusable UI pieces added once pages need shared building blocks (**Sprint 1+**).  |

In Sprint 0, what actually has code is the **plumbing**: `main.py` (with `/` and `/health`), `core/config.py`, `core/database.py`, and on the frontend the `Home.jsx` page plus `services/api.js` that connects the two. Everything else is a clearly labeled, empty drawer — waiting for the feature that belongs in it.

That is the whole map. When in doubt about where a new file goes, return to the table in Section 6, and remember the guiding idea: **every folder is a home with a single, clear job.**

---

## MVC layer map

The folders above also line up with the **Model–View–Controller** pattern (see
[`PROJECT_ARCHITECTURE.md` → MVC Architecture](PROJECT_ARCHITECTURE.md#mvc-architecture)).
Use this to see *which files are Model, View, or Controller*.

### Backend (`backend/`)

```
backend/app/
├── models/                 # MODEL  — SQLAlchemy ORM tables (e.g. user.py)
├── schemas/                # MODEL  — Pydantic data shapes (user.py, token.py)
├── core/
│   ├── database.py         # MODEL  — engine / SessionLocal / Base / get_db
│   ├── config.py           # MODEL  — typed Settings (configuration data)
│   ├── deps.py             # CONTROLLER — request dependencies / guards
│   └── security.py         # CONTROLLER — hashing & JWT logic
├── routers/                # CONTROLLER — FastAPI endpoints (auth.py)
├── services/               # CONTROLLER — business logic (auth_service.py)
└── main.py                 # CONTROLLER — app entry, mounts routers
backend/alembic/versions/   # MODEL  — migrations that create the tables
# (No VIEW on the backend — the View is the React frontend.)
```

### Frontend (`frontend/`)

```
frontend/src/
├── pages/                  # VIEW   — full screens (Landing, Login, Register, Dashboard, Home)
├── components/
│   ├── landing/            # VIEW   — landing section components + Icons
│   └── RequireAuth.jsx     # CONTROLLER — protected-route / navigation logic
├── context/
│   └── AuthContext.jsx     # MODEL  — client-side auth state store
├── services/
│   ├── api.js              # MODEL  — health API client
│   └── authApi.js          # MODEL  — auth API client + token (localStorage) storage
├── data/
│   └── landingContent.js   # MODEL  — landing page content data
└── App.jsx                 # CONTROLLER — route table (URL -> View)
# Page onSubmit/onClick handlers are inline CONTROLLER logic inside VIEW pages.
```

> Note: in React it is idiomatic for a **View** page to contain its own small
> **Controller** handler (e.g. `Login.jsx`'s `onSubmit`). We document the role in
> each file's header comment (`MVC ROLE:`) rather than splitting such files.

> **Sprint 12 (candidate self-service)** added: `components/candidate/`
> (`AvatarUpload`, `CandidateProfileSettings/AccountSettings/SecuritySettings`),
> `components/dashboard/CandidateProfileDropdown.jsx`, the pages
> `CandidateSettingsPage` / `CandidateRecommendedJobsPage` / `CandidateJobDetailsPage`,
> `services/candidateApi.js` self-service calls, and `frontend/public/avatars/`
> (gender-based fallback SVGs). Uploaded avatars are stored server-side under
> `backend/uploads/avatars/` and served at `/files/avatars/`.

## Recruiter Dashboard / Job Sharing / Applicants upgrade — new files

- Frontend components: `components/recruiter/{AvatarUpload,RecruiterProfileSettings,
  RecruiterAccountSettings,RecruiterSecuritySettings,JobPublicLinkCard,
  ApplicantsList,ApplicantMatchCard}.jsx`,
  `components/dashboard/RecruiterProfileDropdown.jsx`,
  `components/public/PublicApplicationFlow.jsx`.
- Frontend pages: `pages/RecruiterSettingsPage.jsx`,
  `pages/RecruiterCandidateDetailsPage.jsx`.
- Static: `public/avatars/recruiter-{generic,male,female}.svg`.
- Backend test: `backend/check_upgrade_api.py`.

## Sprint 17 — Advanced Admin Control Center (added files)
- **Backend** — `models/admin_profile.py`, `models/api_key.py`; `core/crypto.py`
  (Fernet); `schemas/admin_user.py`, `admin_profile.py`, `api_key.py`,
  `admin_job.py`, `admin_company.py`, `admin_matching.py`; services
  `admin_common.py`, `admin_user_service.py`, `admin_admin_user_service.py`,
  `admin_profile_service.py`, `admin_job_service.py`, `admin_company_service.py`,
  `admin_matching_service.py`, `admin_application_service.py`, `api_key_service.py`;
  routers `admin_users.py`, `admin_settings.py`, `admin_jobs.py`,
  `admin_companies.py`, `admin_matching.py`, `admin_applications.py`. Uploaded
  avatars under `backend/uploads/avatars/`. Test `backend/check_admin_cc_api.py`.
- **Frontend** — `components/admin/` (`AdminShell.jsx`, `AdminSettingsLayout.jsx`,
  `AvatarUpload.jsx`, `AdminUserEditModal.jsx`, `ScoreBar.jsx`),
  `components/dashboard/ProfileDropdown.jsx`; `pages/admin/` (Users, Applications,
  Jobs + JobDetails, Companies + CompanyDetails, MatchingRecords, Profile,
  UsersSettings, ApiKeys, Security); services `adminUsersApi`, `adminProfileApi`,
  `adminJobsApi`, `adminCompaniesApi`, `adminMatchingApi`, `apiKeysApi`;
  `utils/avatars.js`, `utils/score.js`; `assets/avatars/*.svg` (role/gender fallbacks).
- Sidebar **Settings removed** (now in the profile dropdown / settings layout).
