# Sprint 1 — Implementation Plan (Landing Page)

The ordered steps used to build the landing page, with commands and how each
was verified. Frontend-only; the backend was not touched.

---

## Phase A — Tailwind CSS setup

### STEP 1 — Install Tailwind v4
```powershell
cd frontend
npm install tailwindcss @tailwindcss/vite        # installed v4.3.1
```

### STEP 2 — Wire Tailwind into Vite
**Edit `frontend/vite.config.js`** — add the plugin:
```js
import tailwindcss from '@tailwindcss/vite'
export default defineConfig({ plugins: [react(), tailwindcss()] })
```

### STEP 3 — Tailwind import + brand theme
**Edit `frontend/src/index.css`** — `@import "tailwindcss";` plus an `@theme`
block defining `--color-brand`, `--color-accent`, `--color-ink`, etc. Each
token becomes a utility (`bg-brand`, `text-accent`, …).

---

## Phase B — Content & icons

### STEP 4 — Content data file
**Create `src/data/landingContent.js`** — exports `NAV_LINKS`, `FEATURES`,
`STEPS`, `CANDIDATE_BENEFITS`, `RECRUITER_BENEFITS`, `PRICING`, `FAQS`.

### STEP 5 — Inline SVG icon set
**Create `src/components/landing/Icons.jsx`** — a data-driven `<Icon name=…/>`
plus named UI icons (`IconMenu`, `IconClose`, `IconChevronDown`,
`IconArrowRight`, `IconCheck`).

---

## Phase C — Section components (13)

### STEP 6 — Build each section
**Create** in `src/components/landing/`: `Navbar.jsx`, `Hero.jsx`,
`ProblemSection.jsx`, `SolutionSection.jsx`, `FeaturesSection.jsx`,
`HowItWorksSection.jsx`, `CandidateBenefits.jsx`, `RecruiterBenefits.jsx`,
`AIMatchingSection.jsx`, `PricingSection.jsx`, `FAQSection.jsx`,
`CTASection.jsx`, `Footer.jsx`.

Stateful components: `Navbar` (mobile menu `useState`), `FAQSection`
(accordion `useState`). All others are presentational.

---

## Phase D — Compose & mount

### STEP 7 — The page
**Create `src/pages/Landing.jsx`** — imports and arranges all 13 sections
(Navbar → main(sections) → Footer).

### STEP 8 — Render it
**Edit `src/App.jsx`** — render `<Landing/>` instead of `<Home/>`.

---

## Phase E — Verify

### STEP 9 — Production build (compile check)
```powershell
cd frontend
npm run build      # 32 modules transformed, 0 errors
```

### STEP 10 — Live render + screenshots
```powershell
backend\.venv\Scripts\python.exe docs\tools\capture_screenshots_sprint01.py
```
The capture script boots Vite, asserts the page rendered ("Get matched" +
`#features` present), then captures all 9 screenshots (desktop full page,
per-section, and mobile with the menu open).

---

## Phase F — Docs & PDF

### STEP 11 — Sprint docs + PDF
```powershell
backend\.venv\Scripts\python.exe docs\tools\build_pdf.py 1   # -> sprint-01.pdf
```

---

## Out of scope (confirmed not done)
- ❌ Authentication / login / register logic
- ❌ Database tables or backend endpoints
- ❌ Real routing — Get Started / Login are placeholders (`console.log`)
