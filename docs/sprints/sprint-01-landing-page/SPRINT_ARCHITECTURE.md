# Sprint 1 — Architecture (Landing Page)

> **Sprint goal:** Build a professional, fully responsive **public landing
> page** for XQuesty that explains the product to candidates and recruiters and
> funnels visitors toward "Get Started". **Frontend only** — no authentication,
> no database, no backend changes.

**Stack decisions for this sprint:** styling with **Tailwind CSS v4** (utility
classes + a CSS `@theme` of brand tokens); visuals with **hand-written inline
SVG** and CSS gradients (no image files, no icon dependency).

> **Design source (Stitch).** The page is designed in **Google Stitch** first
> (desktop + mobile), then implemented in React — see
> [`STITCH_DESIGN.md`](STITCH_DESIGN.md) for the prompt, generated screens,
> component mapping, and responsive strategy.

---

## 1. Scope

**In scope**
- A single marketing page composed of 13 sections (navbar → footer).
- Responsive design (mobile, tablet, desktop).
- Light interactivity: mobile menu toggle, FAQ accordion, smooth-scroll nav.
- Placeholder call-to-action buttons.

**Explicitly OUT of scope (per instructions)**
- ❌ Authentication / login / register logic
- ❌ Database tables or backend endpoints
- ❌ Routing to real `/login` or `/register` pages

**Placeholder buttons** (wired to nothing yet, labelled for the future):
| Button | Future target | Sprint 1 behaviour |
|--------|---------------|--------------------|
| Get Started | `/register` | placeholder (no-op / `console.log`) |
| Login | `/login` | placeholder (no-op / `console.log`) |

---

## 2. Where this lives

Everything is in the **frontend** (`frontend/src/`). The backend is untouched.
The landing page replaces the Sprint 0 demo Home page as the app's front page:
`App.jsx` renders `<Landing />` instead of `<Home />`. (`Home.jsx` is retained
for reference but no longer shown.)

**New dependencies this sprint:** `tailwindcss` + `@tailwindcss/vite` (v4).
Tailwind is wired into Vite via a plugin — no `tailwind.config.js`, no PostCSS
file. The theme is defined in CSS.

---

## 3. Component architecture

The page is a **composition of small, single-purpose components**. One section
= one component = one `.jsx` file. This is the core React lesson of this sprint:
build big pages by assembling small, readable pieces.

```
Landing.jsx  (the page — imports & arranges every section in order)
│
├── <Navbar/>              sticky top bar: logo, nav links, Login + Get Started
│
├── <main>
│   ├── <Hero/>            headline, sub-headline, primary CTAs, hero visual
│   ├── <ProblemSection/>  the pain: hiring/job-search is slow & noisy
│   ├── <SolutionSection/> how XQuesty fixes it
│   ├── <FeaturesSection/> grid of product features (data-driven)
│   ├── <HowItWorksSection/> numbered steps (data-driven)
│   ├── <CandidateBenefits/> value for job seekers
│   ├── <RecruiterBenefits/> value for recruiters
│   ├── <AIMatchingSection/> explains the CV↔job matching engine
│   ├── <PricingSection/>  pricing tiers (data-driven)
│   ├── <FAQSection/>      accordion of common questions (data-driven, stateful)
│   └── <CTASection/>      final "ready to start?" conversion block
│
└── <Footer/>              link columns, copyright, socials
```

Icons used across sections come from one small module, `Icons.jsx`, which
exports reusable **inline SVG** components (e.g. `<IconMatch/>`, `<IconCV/>`).

### Why this structure
- **Readability:** `Landing.jsx` reads like a table of contents.
- **Isolation:** each section's markup lives in its own file.
- **Teaching:** you learn props, lists/keys, conditional rendering, and
  component state in small doses, one component at a time.

---

## 4. Data-driven content

Repetitive content (features, steps, benefits, pricing tiers, FAQs, nav links)
lives in one file and components `map()` over it:

```
src/data/landingContent.js   ->  exports arrays of plain objects
```

This teaches the React list pattern (`array.map(...)` with a stable `key`) and
keeps content edits in one obvious place instead of buried in markup.

```js
export const FEATURES = [
  { icon: "match", title: "AI Matching", text: "..." },
  { icon: "cv",    title: "CV Parsing", text: "..." },
  // ...
];
```

---

## 5. Design system (Tailwind theme)

Brand tokens are declared once in `src/index.css` inside Tailwind's `@theme`
block. Each token becomes a utility class automatically.

| Token | Value | Generated utilities |
|-------|-------|---------------------|
| `--color-brand` | #6d28d9 violet | `bg-brand`, `text-brand`, `border-brand` |
| `--color-brand-dark` | #5b21b6 | `bg-brand-dark`, … (hover states) |
| `--color-brand-light` | #8b5cf6 | gradients/accents |
| `--color-accent` | #059669 emerald | `text-accent`, `bg-accent` |
| `--color-ink` | #1f2937 | `text-ink` (body text) |
| `--color-muted` | #6b7280 | `text-muted` (secondary text) |
| `--color-surface` | #f8f7fc | `bg-surface` (alternating sections) |
| `--font-sans` | Inter/system | `font-sans` |

Shared visual patterns (button styles, section padding, the centered content
container) are expressed as **repeated Tailwind class combinations**, kept
consistent by convention:
- **Container:** `mx-auto max-w-6xl px-6`
- **Section padding:** `py-20`
- **Primary button:** `bg-brand text-white hover:bg-brand-dark rounded-lg px-6 py-3 font-semibold`
- **Section heading:** `text-3xl md:text-4xl font-bold text-ink`

---

## 6. Responsive design strategy

Tailwind is **mobile-first**: unprefixed classes apply to all sizes; prefixed
classes (`md:`, `lg:`) apply from that breakpoint up.

| Breakpoint | Tailwind prefix | Min width | Typical use |
|------------|-----------------|-----------|-------------|
| Mobile | (none) | 0 | single column; hamburger menu |
| Tablet | `md:` | 768px | 2-column grids; larger type |
| Desktop | `lg:` | 1024px | full multi-column grids; hero side-by-side |

Layout tools: **Flexbox** (`flex`) for the navbar/rows, **Grid**
(`grid grid-cols-1 md:grid-cols-3`) for feature/pricing cards, responsive type
(`text-3xl md:text-5xl`), and `max-w-*` containers.

---

## 7. Interactivity (the only stateful bits)

Three small pieces of React state — everything else is static presentation:

1. **Navbar mobile menu** — `useState(false)` toggles the menu on small screens.
2. **FAQ accordion** — `useState` tracks which question is expanded.
3. **Smooth-scroll navigation** — navbar links use in-page anchors
   (`#features`, `#pricing`, `#faq`, …); `scroll-behavior: smooth` (in
   `index.css`) does the animation. Sections carry matching `id`s. No router.

---

## 8. Accessibility & semantics

- Semantic landmarks: `<header>`, `<nav>`, `<main>`, `<section>`, `<footer>`.
- Each section has a heading and an `id` for anchor navigation.
- Buttons are real `<button>`/`<a>` elements with discernible text.
- Inline SVG icons are marked `aria-hidden`; the mobile-menu button has an
  `aria-label`. Color contrast follows the token palette.

---

## 9. Files this sprint will add/edit

See `SPRINT_FOLDER_STRUCTURE.md` for the exact tree. In short: configure
Tailwind (`vite.config.js`, `index.css`), add 1 page, 13 section components, an
`Icons.jsx`, 1 content data file, and edit `App.jsx`.

---

## 10. Screenshots planned

Generated automatically (the Sprint 0 `capture_screenshots.py` tooling, pointed
at this page): `01-landing-home-desktop`, `02-navbar`, `03-hero-section`,
`04-features-section`, `05-how-it-works-section`, `06-pricing-section`,
`07-faq-section`, `08-footer`, `09-mobile-responsive`.

---

## 11. Exit criteria (Sprint 1 "done")

- [ ] All 13 sections render in order on the landing page
- [ ] Tailwind is wired into Vite and the theme tokens work
- [ ] Navbar is sticky; links smooth-scroll to sections
- [ ] Get Started / Login render as labelled placeholders
- [ ] Layout is correct at mobile / tablet / desktop widths
- [ ] Mobile hamburger menu and FAQ accordion work
- [ ] No backend/auth/db code introduced
- [ ] Sprint 1 docs written + PDF generated with screenshots embedded
