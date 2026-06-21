# MVC Chapter — Sprint 1: Landing Page

## Sprint title
**Sprint 01 — Landing Page** (the public marketing page: React + Tailwind v4,
data-driven section components).

## MVC Overview

Sprint 1 is a **frontend-only** sprint, so MVC is expressed entirely in React.
The page content lives in a data Model, the section components are the View, and
the small bits of interactivity (mobile menu toggle, button navigation) are the
Controller logic embedded in components.

| Layer | Sprint 1 files |
|-------|----------------|
| **Model** | `frontend/src/data/landingContent.js` (content data) |
| **View** | `frontend/src/pages/Landing.jsx` + the section components in `frontend/src/components/landing/` (`Hero`, `FeaturesSection`, `HowItWorksSection`, `PricingSection`, `FAQSection`, `Footer`, …) and `Icons.jsx` |
| **Controller** | the interactive handlers inside `Navbar.jsx` (mobile menu toggle, button navigation) |

> No backend changes this sprint. The "Model" here is **client-side content
> data**, which is exactly what XQuesty's frontend MVC mapping classifies as
> Model (alongside services/state).

---

## Model Files

### File
`frontend/src/data/landingContent.js`

**Why it is Model:**
It is the **data** the page is built from — arrays of features, steps, benefits,
pricing tiers, and FAQs. It holds no markup and no logic; Views import it and
render it. A single source of truth for content is a Model concern.

**Purpose:**
Keep all repetitive landing content in one editable place so components stay thin
and data-driven.

**Important code:**
```js
export const FEATURES = [
  { icon: "match", title: "AI Matching", text: "Our engine scores every CV against every job..." },
  { icon: "cv", title: "Smart CV Parsing", text: "Upload a CV and XQuesty extracts skills..." },
  // ...
];

export const NAV_LINKS = [
  { label: "Features", href: "#features" },
  { label: "Pricing", href: "#pricing" },
  // ...
];
```

**Screenshot:**
![Model — landing content data](screenshots/10-mvc-model-landingcontent-code.png)

**Explanation:**
Editing a feature/price/FAQ here updates the page with no JSX surgery — the View
just `.map()`s over this Model.

---

## View Files

### File
`frontend/src/pages/Landing.jsx`

**Why it is View:**
A pure presentation page. Its only job is to compose the section components into
the page the user sees, in order.

**Purpose:**
Arrange Navbar → sections → Footer.

**Important code:**
```jsx
export default function Landing() {
  return (
    <>
      <Navbar />
      <main>
        <Hero />
        <FeaturesSection />
        <HowItWorksSection />
        <PricingSection />
        <FAQSection />
        {/* ... */}
      </main>
      <Footer />
    </>
  );
}
```

**Screenshot:**
![View — full landing page](screenshots/01-landing-home-desktop.png)

**Explanation:**
Reading this file is like reading the page outline. No data, no handlers — just
structure.

---

### File
`frontend/src/components/landing/FeaturesSection.jsx` *(representative section)*

**Why it is View:**
A presentation component. It renders a grid of feature cards from the `FEATURES`
Model. The other sections (`Hero`, `HowItWorksSection`, `PricingSection`,
`FAQSection`, `Footer`, the two benefits sections) follow the same pattern.

**Purpose:**
Display the product features as cards.

**Important code:**
```jsx
import { FEATURES } from "../../data/landingContent";

{FEATURES.map((feature) => (
  <div key={feature.title} className="rounded-2xl border ...">
    <Icon name={feature.icon} className="h-6 w-6" />
    <h3>{feature.title}</h3>
    <p>{feature.text}</p>
  </div>
))}
```

**Screenshot:**
![View — features section](screenshots/04-features-section.png)
![View — pricing section](screenshots/06-pricing-section.png)

**Explanation:**
The component is *only* presentation: it maps Model data to markup. This is the
clean View ↔ Model separation the data file makes possible.

---

### File
`frontend/src/components/landing/Icons.jsx`

**Why it is View:**
A library of inline SVG icons — pure visual assets used by the View components.

**Purpose:**
Provide an `Icon` component and named icons referenced by the content Model's
`icon` strings.

**Important code:**
```jsx
export function Icon({ name, className }) { /* returns the matching <svg> */ }
```

**Screenshot:**
![View — icon library](screenshots/11-mvc-view-icons-code.png)

**Explanation:**
Icons are part of what the user *sees*, so they belong to the View layer.

---

## Controller Files

### File
`frontend/src/components/landing/Navbar.jsx`

**Why it is Controller (the interactive parts):**
The Navbar's markup is View, but it also contains the sprint's only **control
logic** — the mobile menu open/close state and the button navigation handlers.
That handler logic (responding to user events, deciding navigation) is the
Controller role embedded in the component.

**Purpose:**
Toggle the mobile menu and route the Login / Get Started buttons.

**Important code:**
```jsx
const [open, setOpen] = useState(false);              // menu state
const navigate = useNavigate();
const go = (target) => navigate(target);              // navigation handler

<button onClick={() => setOpen(!open)}>{open ? <IconClose/> : <IconMenu/>}</button>
<button onClick={() => go("/login")}>Login</button>
<button onClick={() => go("/register")}>Get Started</button>
```

**Screenshot:**
![Controller — navbar handlers](screenshots/12-mvc-controller-navbar-code.png)
![View — mobile menu open](screenshots/09-mobile-responsive.png)

**Explanation:**
Toggling state in response to a click, and navigating on a button press, are
event-handler/navigation responsibilities — the Controller side of the component.
(The actual `/login` and `/register` destinations become real pages in Sprint 2.)

---

## MVC Flow

How a section renders, and how a click is handled:

```
MODEL           landingContent.js  (FEATURES, NAV_LINKS, PRICING, FAQS ...)
  |
  v  imported + .map()
VIEW            FeaturesSection.jsx / PricingSection.jsx / ... render cards
                Landing.jsx composes them into the page
  |
  | user clicks "Get Started" / hamburger
  v
CONTROLLER      Navbar.jsx handler  -> setOpen(...) (toggle menu)
                                    -> navigate("/register") (Sprint 2 route)
```

**One-line summary:** content lives in the **Model**, the **View** maps it into
the page, and the small **Controller** handlers in Navbar react to user input.
