# Sprint 1 — Folder Structure (Landing Page)

All changes are inside `frontend/`. **NEW** = created this sprint, **EDIT** =
modified. Styling is Tailwind v4 (utility classes in JSX), so there are **no
per-component `.css` files** — the only stylesheet is `index.css` (Tailwind
import + theme). The backend is untouched.

```
frontend/
├── vite.config.js                      EDIT  (add @tailwindcss/vite plugin)
├── package.json                        EDIT  (tailwindcss deps added by npm)
└── src/
    ├── index.css                       EDIT  (@import "tailwindcss" + @theme tokens)
    ├── main.jsx                        (unchanged — already imports index.css)
    ├── App.jsx                         EDIT  (render <Landing/> instead of <Home/>)
    ├── pages/
    │   ├── Home.jsx                    (kept, no longer rendered)
    │   └── Landing.jsx                 NEW   the page: composes all 13 sections
    │
    ├── components/
    │   └── landing/                    NEW   all landing sections live here
    │       ├── Icons.jsx               NEW   reusable inline-SVG icon set
    │       ├── Navbar.jsx              NEW
    │       ├── Hero.jsx                NEW
    │       ├── ProblemSection.jsx      NEW
    │       ├── SolutionSection.jsx     NEW
    │       ├── FeaturesSection.jsx     NEW
    │       ├── HowItWorksSection.jsx   NEW
    │       ├── CandidateBenefits.jsx   NEW
    │       ├── RecruiterBenefits.jsx   NEW
    │       ├── AIMatchingSection.jsx   NEW
    │       ├── PricingSection.jsx      NEW
    │       ├── FAQSection.jsx          NEW
    │       ├── CTASection.jsx          NEW
    │       └── Footer.jsx              NEW
    │
    └── data/
        └── landingContent.js           NEW   content arrays (features, pricing, faqs, …)
```

## Naming conventions
- **Components:** `PascalCase.jsx`, default-exported.
- **Styling:** Tailwind utility classes directly in the JSX `className`. Brand
  colors come from the `@theme` tokens in `index.css` (`bg-brand`, `text-accent`…).
- **Icons:** named exports from `Icons.jsx` (e.g. `import { IconMatch } from "./Icons"`).
- **Section ids:** lowercase, used for anchor nav — `#features`, `#how-it-works`,
  `#pricing`, `#faq`, etc.

## What imports what
```
main.jsx
  └─ index.css                              (Tailwind + theme, global)
  └─ App.jsx
       └─ pages/Landing.jsx
            ├─ components/landing/Navbar.jsx … Footer.jsx
            │     └─ components/landing/Icons.jsx        (shared SVG icons)
            └─ data/landingContent.js                    (sections map over this)
```

## File count for Sprint 1
| Type | Count |
|------|-------|
| Page components | 1 (`Landing.jsx`) |
| Section components | 13 `.jsx` |
| Icon module | 1 (`Icons.jsx`) |
| Data | 1 (`landingContent.js`) |
| Config/style edits | `vite.config.js`, `index.css` |
| App edit | `App.jsx` |

Each file is explained in `SPRINT_REPORT.md` using the standard
File / Purpose / Why / Code / Explanation format.
