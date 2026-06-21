# Sprint 1 — Report (Landing Page)

**Sprint:** 1 — Landing Page
**Status:** Complete. Frontend-only; no auth, no database, no backend changes.
**Stack added:** Tailwind CSS v4 (`tailwindcss` + `@tailwindcss/vite`).

> **Stitch retrofit (2026-06-20, Phase B) — fuller rebuild.** This sprint was
> brought through the permanent **Stitch-first** workflow: desktop + mobile landing
> designs were generated in Google Stitch and approved, then the React sections
> were **substantially restyled** to match them. See [`STITCH_DESIGN.md`](STITCH_DESIGN.md)
> for prompts, generated screens, component mapping, and the full list of design
> decisions. Headline changes in this pass: a much bolder `font-black` hero
> ("Hire smarter. / **Get hired faster.**") with an emoji eyebrow and glow,
> **pill buttons** throughout, emerald feature icon tiles, "The XQuesty Journey"
> circular steps with a connector line, a floating "Most popular" pricing card,
> rounded FAQ cards, and a large `rounded-[3rem]` CTA panel. Real content
> (`landingContent.js`, Pro = $49) and the no-image-assets approach were kept.

---

## 1. Summary

Built a professional, responsive public landing page for XQuesty made of 13
section components composed by a single `Landing.jsx` page. Styling is Tailwind
v4 utility classes driven by a brand `@theme`; icons and visuals are hand-drawn
inline SVG / CSS (no image files). Content lives in one data file. The page
compiles cleanly (`npm run build`: 32 modules, 0 errors) and renders correctly
on desktop and mobile (verified by an automated render check before capture).

---

## 2. Tailwind setup

### File: `frontend/vite.config.js` (EDIT)
Added the `@tailwindcss/vite` plugin so Vite generates Tailwind's CSS by
scanning the JSX. No `tailwind.config.js`/PostCSS file needed in v4.

### File: `frontend/src/index.css` (EDIT)
`@import "tailwindcss";` then an `@theme { … }` block defining brand tokens
(`--color-brand` #6d28d9, `--color-accent` #059669, `--color-ink`, `--color-muted`,
`--color-surface`, `--font-sans`). Each token auto-generates utilities
(`bg-brand`, `text-accent`, …). Base rules add smooth scrolling and
`scroll-margin-top` so the sticky navbar never hides a section heading.

---

## 3. Content & icons

### File: `src/data/landingContent.js` (NEW)
**Purpose:** single source of truth for repeated content. **Exports:**
`NAV_LINKS`, `FEATURES`, `STEPS`, `CANDIDATE_BENEFITS`, `RECRUITER_BENEFITS`,
`PRICING`, `FAQS` — arrays of plain objects. **Why:** components `map()` over
these, so content edits happen in one file. The `icon` strings reference
`Icons.jsx`.

### File: `src/components/landing/Icons.jsx` (NEW)
**Purpose:** all icons as inline SVG (no dependency). **Exports:** `Icon({name})`
for data-driven icons, and named icons `IconMenu/IconClose/IconChevronDown/
IconArrowRight/IconCheck`. **Key idea:** `stroke: currentColor` lets Tailwind
text-color classes recolor any icon.

---

## 4. Section components (`src/components/landing/`)

| Component | Role | Notable React concept |
|-----------|------|-----------------------|
| `Navbar.jsx` | Sticky bar: logo, nav links, Login/Get Started | `useState` mobile menu toggle |
| `Hero.jsx` | Headline, CTAs, fake "Top matches" card | array `.map` for the mockup rows |
| `ProblemSection.jsx` | 3 pain-point cards | local data array |
| `SolutionSection.jsx` | Solution copy + checklist + stat cards | list rendering |
| `FeaturesSection.jsx` | 6-feature responsive grid | data-driven from `FEATURES` |
| `HowItWorksSection.jsx` | 4 numbered steps | data-driven from `STEPS` |
| `CandidateBenefits.jsx` | "For candidates" grid | data-driven |
| `RecruiterBenefits.jsx` | "For recruiters" (brand bg) | data-driven |
| `AIMatchingSection.jsx` | Explains matching + CV→score visual | pure CSS/JSX diagram |
| `PricingSection.jsx` | 3 pricing tiers | conditional styling on `highlighted` |
| `FAQSection.jsx` | Accordion | `useState` open index, conditional render |
| `CTASection.jsx` | Final gradient CTA panel | placeholder buttons |
| `Footer.jsx` | Link columns + copyright | nested `.map` |

**Placeholder buttons:** Get Started and Login call `console.log("navigate -> /register|/login")`. Real routing arrives in Sprint 2.

### File: `src/pages/Landing.jsx` (NEW)
Imports all 13 sections and renders them in order inside
`<Navbar/> <main>…</main> <Footer/>`. Reads like the page's outline.

### File: `src/App.jsx` (EDIT)
Now renders `<Landing/>` instead of the Sprint 0 `<Home/>` (kept for reference).

---

## 5. Layout explanation

- **Container pattern:** every section centers content with `mx-auto max-w-6xl px-6`.
- **Section rhythm:** consistent vertical spacing via `py-20`; alternating
  backgrounds (`bg-surface`, white, `bg-brand`) create visual separation.
- **Cards & grids:** features/benefits/pricing use CSS Grid
  (`grid sm:grid-cols-2 lg:grid-cols-3`) so cards reflow by screen size.
- **Anchors:** sections carry ids (`#features`, `#how-it-works`, `#pricing`,
  `#faq`); navbar links jump to them with smooth scrolling.

## 6. Responsive design explanation

Tailwind is **mobile-first**: base classes target phones; `md:`/`lg:` prefixes
enhance larger screens.
- **Navbar:** desktop links/actions are `hidden md:flex`; the hamburger is
  `md:hidden`. The mobile menu is toggled with `useState`.
- **Hero / Solution / AI Matching:** `grid md:grid-cols-2` — stacked on mobile,
  side-by-side on desktop.
- **Grids:** `grid-cols-1 sm:grid-cols-2 lg:grid-cols-3/4` for cards.
- **Type:** fluid sizes like `text-4xl md:text-5xl`.
Verified at 1366px (desktop) and 390px (mobile) — see screenshots 01 and 09.

---

## 7. How to test

```powershell
# run the frontend
cd frontend
npm run dev          # http://localhost:5173
```
Then check:
- Page shows the hero "Hire smarter. Get hired faster." and all sections.
- Navbar links smooth-scroll to Features / How it works / Pricing / FAQ.
- Resize the window below 768px: the hamburger menu appears and works.
- Click a FAQ question: it expands/collapses.
- Click Get Started / Login: a `navigate -> /…` line logs in the browser console.

```powershell
# compile check
cd frontend; npm run build       # expect 0 errors

# regenerate screenshots + PDF
backend\.venv\Scripts\python.exe docs\tools\capture_screenshots_sprint01.py
backend\.venv\Scripts\python.exe docs\tools\build_pdf.py 1
```

---

## 8. Problems & fixes

| # | Problem | Cause | Fix |
|---|---------|-------|-----|
| 1 | Needed a styling system | Plain CSS chosen in Sprint 0 plan | Switched to Tailwind v4 per request; wired via `@tailwindcss/vite` (no config file) |
| 2 | No image assets for visuals | New project | Hand-drew inline SVG icons + CSS mockups (hero card, CV→score diagram) |
| 3 | Sticky navbar hid section headings on anchor jump | Anchor lands under the fixed header | Added `section[id] { scroll-margin-top: 5rem }` in `index.css` |

---

## 9. Verification checklist

- [x] Tailwind v4 installed and wired into Vite; theme tokens work
- [x] All 13 sections render in order
- [x] Navbar sticky; links smooth-scroll to sections
- [x] Get Started / Login are labelled placeholders (console.log)
- [x] Mobile hamburger menu works
- [x] FAQ accordion works
- [x] Responsive at desktop (1366px) and mobile (390px)
- [x] `npm run build` succeeds (0 errors)
- [x] No backend / auth / database code introduced
- [x] Screenshots captured automatically and embedded in the PDF

---

## 10. Screenshots

Generated automatically with
`docs/tools/capture_screenshots_sprint01.py` (Playwright/Chromium against the
live Vite server) and embedded by `build_pdf.py`.

### 01 — Landing page (desktop, full)
![Landing desktop](screenshots/01-landing-home-desktop.png)

### 02 — Navbar
![Navbar](screenshots/02-navbar.png)

### 03 — Hero section
![Hero](screenshots/03-hero-section.png)

### 04 — Features section
![Features](screenshots/04-features-section.png)

### 05 — How it works section
![How it works](screenshots/05-how-it-works-section.png)

### 06 — Pricing section
![Pricing](screenshots/06-pricing-section.png)

### 07 — FAQ section
![FAQ](screenshots/07-faq-section.png)

### 08 — Footer
![Footer](screenshots/08-footer.png)

### 09 — Mobile responsive (menu open)
![Mobile responsive](screenshots/09-mobile-responsive.png)
