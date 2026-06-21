# Stitch MCP Design — Sprint 1: Landing Page

This chapter documents the **Google Stitch** design step for the XQuesty landing
page (the permanent frontend workflow, STEP 2). It records the exact prompt sent
to Stitch, the generated desktop and mobile screens, the component hierarchy, the
responsive strategy, the design decisions, and how the final React implementation
maps back to the Stitch design.

> **Context:** Stitch generation was validated end-to-end on 2026-06-20 (see
> [`../../architecture/STITCH_INTEGRATION.md`](../../architecture/STITCH_INTEGRATION.md)).
> This is the first sprint of the Phase B retrofit that brings the existing
> Sprints 1–4 UIs through the Stitch-first workflow.

---

## 1. Design system used

All screens were generated against the shared **XQuesty Brand** design system in
Stitch (`assets/12818573245432219414`):

| Token | Value |
|-------|-------|
| Primary | violet `#6d28d9` (hover `#5b21b6`, light `#8b5cf6`) |
| Accent | emerald `#059669` |
| Body / muted text | ink `#1f2937` / `#6b7280` |
| Surface | very light violet `#f8f7fc` |
| Typography | Inter |
| Shape | rounded corners (ROUND_EIGHT), soft shadows, card-based |

Project: `projects/10981221022030183173` ("XQuesty — Recruiting Platform UI").

---

## 2. Prompt sent to Stitch (desktop)

> A long, professional marketing landing page for "XQuesty", an AI-powered
> recruitment SaaS platform connecting candidates and recruiters. Desktop layout,
> top to bottom: sticky **navbar** (logo, "Features / How it works / Pricing /
> FAQ", outlined "Log in" + solid violet "Get Started"); **hero** ("Hire smarter.
> Get hired faster.", AI-matching sub-headline, primary + secondary CTAs, product
> visual); **problem** and **solution** sections; **features** grid (3×2: AI
> Matching, Smart CV Parsing, Talent Search, Interview Management, Real-time
> Notifications, Secure & Private); **how it works** (4 numbered steps);
> **candidate** and **recruiter benefits**; **AI matching** engine section;
> **pricing** (Free $0, Pro $49 highlighted, Enterprise Custom); **FAQ**
> accordion; final violet **CTA** banner; **footer**. XQuesty brand: violet
> `#6d28d9`, emerald `#059669` accents, Inter, generous whitespace, card-based,
> alternating white / light-violet backgrounds.

A second prompt generated the **mobile** (single-column) variant: collapsed
hamburger navbar, stacked hero/CTAs, single-column features, vertically stacked
pricing tiers, stacked footer.

---

## 3. Generated screens

| Screen | Stitch ID | Device |
|--------|-----------|--------|
| XQuesty Landing Page | `projects/10981221022030183173/screens/0599fd4f10d14a0bb1b0f9a8987ce89c` | DESKTOP |
| XQuesty Landing Page (Mobile) | `projects/10981221022030183173/screens/cf3270deb96e45ea89068e6e4ab4c632` | MOBILE |

Both screens' screenshot (PNG) and HTML exports are archived under
[`stitch/`](stitch/) (`landing-desktop.*`, `landing-mobile.*`).

### Desktop design
![Stitch landing — desktop](screenshots/stitch-landing-desktop.png)

### Mobile design
![Stitch landing — mobile](screenshots/stitch-landing-mobile.png)

---

## 4. Component hierarchy (as designed → as built)

The Stitch layout maps one-to-one onto the existing React section components:

```
Landing.jsx (page / View)
├── Navbar           sticky bar: logo, nav links, Login + Get Started, mobile hamburger
├── Hero             headline "Hire smarter. Get hired faster." + CTAs + "Top matches" card
├── ProblemSection   "Hiring is broken on both sides"
├── SolutionSection  one intelligent platform + checklist + stat cards
├── FeaturesSection  3×2 feature grid  (eyebrow: "Platform")
├── HowItWorksSection 4 numbered steps (eyebrow: "Process")
├── CandidateBenefits "Land the role that fits you"
├── RecruiterBenefits "Hire the best, in less time" (brand bg)
├── AIMatchingSection "Fit, measured — not guessed" + CV→score visual
├── PricingSection   Free / Pro (highlighted) / Enterprise  (eyebrow: "Pricing")
├── FAQSection       accordion
├── CTASection       violet "Ready to find your perfect match?" banner
└── Footer           link columns + copyright
```

---

## 5. Responsive strategy

Stitch produced explicit desktop and mobile screens; the React implementation
reproduces that responsiveness with Tailwind's mobile-first breakpoints:

| Breakpoint | Behaviour (matching the Stitch screens) |
|------------|------------------------------------------|
| Mobile (base) | single column; navbar collapses to a hamburger; CTAs stack full-width; pricing tiers stack |
| Tablet (`md:`) | 2-column grids; hero becomes side-by-side |
| Desktop (`lg:`) | full 3-column feature/pricing grids; 4-up steps |

Verified by the captured screenshots `01-landing-home-desktop.png` (1366px) and
`09-mobile-responsive.png` (390px).

---

## 6. Design decisions & divergences from the raw Stitch output

This is a **fuller rebuild** (not a light refinement): the section components were
restyled to match the Stitch design language closely, while keeping XQuesty's real
data and engineering conventions (the 13-component structure and `landingContent.js`
content are retained; only styling/markup changed).

**Restyled to match Stitch:**
1. **Hero.** Massive `font-black` headline on two lines — "Hire smarter." (ink) /
   "Get hired faster." (violet) — an emoji eyebrow pill ("🚀 AI-Powered Recruiting
   2.0"), big **pill** CTAs ("Get Started Free" / "Log in"), and a stronger glow
   behind the "Top matches" card.
2. **Pill buttons everywhere** (`rounded-full`) — navbar, hero, pricing, CTA —
   replacing the previous `rounded-lg` buttons.
3. **Features.** Heading "Powerful tools for modern teams"; cards use
   `hover:shadow-xl` and **emerald** icon tiles that scale on hover.
4. **How it works → "The XQuesty Journey".** Circular numbered badges
   (`rounded-full`, shadowed) on a horizontal **connector line**.
5. **Pricing.** The Pro tier now has a **floating "Most popular" badge**,
   `border-4 border-brand`, and `md:scale-105` so it visibly pops.
6. **FAQ.** Spaced `rounded-2xl` cards (the open card gets a brand border + shadow)
   instead of a single divided list.
7. **Final CTA.** A large `rounded-[3rem]` violet panel with a `font-black`
   headline, a soft glow, and big pill buttons.

**Kept from XQuesty (deliberate divergences):**
1. **Real content over invented copy.** Stitch invented copy (e.g. "Pro $99",
   "Request Demo"); the app keeps canonical `landingContent.js` — Pro is **$49**.
2. **No image dependencies.** Stitch's hero/solution/engine use generated images;
   the React build keeps pure-CSS/JSX equivalents (the "Top matches" card, the
   CV→score engine visual) — visually equivalent, no binary assets.
3. **Brand fidelity.** Violet `#6d28d9` primary, emerald `#059669` accents, Inter,
   rounded cards, alternating white / light-violet backgrounds.

---

## 7. How the React implementation maps to the Stitch design

| Stitch design element | React file |
|-----------------------|------------|
| Sticky navbar + hamburger | `components/landing/Navbar.jsx` |
| Hero + "Top matches" card | `components/landing/Hero.jsx` |
| Features grid | `components/landing/FeaturesSection.jsx` |
| Numbered steps | `components/landing/HowItWorksSection.jsx` |
| Pricing tiers (Pro highlighted) | `components/landing/PricingSection.jsx` |
| FAQ accordion | `components/landing/FAQSection.jsx` |
| Final CTA banner | `components/landing/CTASection.jsx` |
| Footer | `components/landing/Footer.jsx` |
| Content (features, steps, pricing, FAQ) | `data/landingContent.js` (Model) |

The result is the live page captured in `screenshots/01-landing-home-desktop.png`,
which faithfully reproduces the approved Stitch design.
