# Sprint 0 — Folder Structure

This is the exact structure created during Sprint 0. Folders marked
*(empty)* are intentional "homes waiting for code" that later sprints fill.

```
xquesty/
├── README.md                       Project front door
├── .gitignore                      Keeps .env, .venv, node_modules out of git
├── run-backend.bat                 Start FastAPI backend
├── run-frontend.bat                Start React frontend
├── run-all.bat                     Start BOTH in separate windows
│
├── backend/
│   ├── .env.example                Template for backend secrets
│   ├── requirements.txt            Python dependencies (Sprint 0 set)
│   ├── .venv/                      Python 3.12 virtual env (gitignored)
│   ├── alembic/
│   │   └── versions/               Migration files (empty until Sprint 1)
│   └── app/
│       ├── __init__.py             Marks "app" as a Python package
│       ├── main.py                 FastAPI entry point (/, /health, CORS)
│       ├── core/
│       │   ├── __init__.py
│       │   ├── config.py           Settings from .env (pydantic-settings)
│       │   └── database.py         engine / SessionLocal / Base / get_db
│       ├── models/    (empty)      SQLAlchemy ORM tables (Sprint 1+)
│       ├── schemas/   (empty)      Pydantic request/response shapes (Sprint 1+)
│       ├── routers/   (empty)      API endpoint groups (Sprint 1+)
│       ├── services/  (empty)      Business logic (Sprint 1+)
│       └── utils/     (empty)      Small helpers (as needed)
│
├── frontend/
│   ├── index.html                  HTML shell, title "XQuesty"
│   ├── package.json                npm scripts + React/Vite deps
│   ├── vite.config.js              Vite configuration
│   ├── eslint.config.js            Linting rules
│   ├── .env.example                VITE_API_BASE_URL template
│   ├── node_modules/               npm packages (gitignored)
│   ├── public/                     Static files served as-is
│   └── src/
│       ├── main.jsx                React entry; mounts <App/> into #root
│       ├── App.jsx                 Root component; renders <Home/>
│       ├── App.css                 Home page styles
│       ├── index.css               Global styles/reset
│       ├── assets/                 Images/icons
│       ├── pages/
│       │   └── Home.jsx            Landing page; pings backend /health
│       ├── components/  (empty)    Reusable UI (later)
│       └── services/
│           └── api.js              fetch helper (getApiHealth)
│
└── docs/
    ├── README.md                   Docs index
    ├── architecture/
    │   ├── PROJECT_ARCHITECTURE.md
    │   ├── DATABASE_ARCHITECTURE.md
    │   ├── API_ARCHITECTURE.md
    │   ├── FOLDER_STRUCTURE.md
    │   └── DEVELOPMENT_GUIDE.md
    ├── tools/
    │   └── build_pdf.py            Markdown -> PDF generator (xhtml2pdf)
    └── sprints/
        └── sprint-00/
            ├── SPRINT_ARCHITECTURE.md
            ├── SPRINT_FOLDER_STRUCTURE.md   (this file)
            ├── SPRINT_IMPLEMENTATION_PLAN.md
            ├── SPRINT_REPORT.md
            ├── screenshots/
            └── sprint-00.pdf
```

## Files created in Sprint 0 (count)

| Area | New files (hand-written) |
|------|--------------------------|
| Root | `README.md`, `.gitignore`, 3× `.bat` |
| Backend | `requirements.txt`, `.env.example`, `app/main.py`, `core/config.py`, `core/database.py`, 7× `__init__.py` |
| Frontend (customized from Vite) | `pages/Home.jsx`, `services/api.js`, rewrote `App.jsx` / `App.css` / `index.css`, `.env.example`, edited `index.html` |
| Docs | 5 architecture docs, 4 sprint docs, `README.md`, `tools/build_pdf.py` |

For the full per-file explanation, see `SPRINT_REPORT.md`.
