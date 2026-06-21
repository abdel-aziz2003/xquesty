/*
 * src/data/landingContent.js
 * ==========================
 * Single source of truth for the landing page's repetitive content.
 *
 * Components import these arrays and render them with `.map(...)`. Editing a
 * feature, price, or FAQ here updates the page — no JSX surgery required.
 * The `icon` strings map to icons defined in components/landing/Icons.jsx.
 */

// Navbar links — `href` values match the `id`s on each <section>.
export const NAV_LINKS = [
  { label: "Features", href: "#features" },
  { label: "How it works", href: "#how-it-works" },
  { label: "Pricing", href: "#pricing" },
  { label: "FAQ", href: "#faq" },
];

// Product features (FeaturesSection).
export const FEATURES = [
  { icon: "match", title: "AI Matching", text: "Our engine scores every CV against every job so the strongest fits surface first." },
  { icon: "cv", title: "Smart CV Parsing", text: "Upload a CV and XQuesty extracts skills, experience, and education automatically." },
  { icon: "search", title: "Talent Search", text: "Recruiters filter and search a structured candidate pool in seconds." },
  { icon: "interview", title: "Interview Management", text: "Plan, track, and manage interviews without leaving the platform." },
  { icon: "bell", title: "Real-time Notifications", text: "Candidates and recruiters stay in sync with instant status updates." },
  { icon: "shield", title: "Secure & Private", text: "Role-based access and encrypted credentials keep your data protected." },
];

// How it works (HowItWorksSection).
export const STEPS = [
  { number: "01", title: "Create your profile", text: "Candidates build a profile; recruiters set up their company in minutes." },
  { number: "02", title: "Upload or post", text: "Candidates upload a CV; recruiters publish job offers." },
  { number: "03", title: "Let AI match", text: "XQuesty ranks candidates and jobs by real fit, not just keywords." },
  { number: "04", title: "Connect & hire", text: "Shortlist, interview, and make the hire — all tracked in one place." },
];

// Candidate value props (CandidateBenefits).
export const CANDIDATE_BENEFITS = [
  { icon: "target", title: "Jobs that actually fit", text: "Stop scrolling irrelevant listings — see roles matched to your real skills." },
  { icon: "bolt", title: "Apply in one click", text: "Your parsed CV fills applications instantly." },
  { icon: "chart", title: "Know where you stand", text: "Track every application's status in real time." },
  { icon: "sparkles", title: "Get noticed", text: "Strong matches push your profile to the top of recruiter searches." },
];

// Recruiter value props (RecruiterBenefits).
export const RECRUITER_BENEFITS = [
  { icon: "users", title: "Better candidates, faster", text: "AI surfaces the strongest applicants first." },
  { icon: "search", title: "Search a structured pool", text: "Filter by skills, experience, and location instantly." },
  { icon: "briefcase", title: "Manage every opening", text: "Post jobs and track pipelines from one dashboard." },
  { icon: "clock", title: "Cut time-to-hire", text: "Automated matching and scheduling remove the busywork." },
];

// Pricing tiers (PricingSection). `highlighted` styles the recommended plan.
export const PRICING = [
  {
    name: "Free",
    price: "$0",
    period: "/month",
    tagline: "For individuals getting started",
    features: ["1 active job post", "Basic AI matching", "Up to 50 candidates", "Email support"],
    cta: "Get Started",
    highlighted: false,
  },
  {
    name: "Pro",
    price: "$49",
    period: "/month",
    tagline: "For growing teams",
    features: ["10 active job posts", "Advanced AI matching", "Unlimited candidates", "Interview scheduling", "Priority support"],
    cta: "Start Pro",
    highlighted: true,
  },
  {
    name: "Enterprise",
    price: "Custom",
    period: "",
    tagline: "For large organizations",
    features: ["Unlimited job posts", "Custom matching models", "SSO & admin controls", "Dedicated manager", "SLA support"],
    cta: "Contact Sales",
    highlighted: false,
  },
];

// Frequently asked questions (FAQSection).
export const FAQS = [
  { q: "Is XQuesty free to try?", a: "Yes. The Free plan lets you explore the core features with no credit card required." },
  { q: "How does the AI matching work?", a: "We parse CVs and job descriptions into structured skills, then score the overlap, weighting experience and role requirements." },
  { q: "Do I need to install anything?", a: "No. XQuesty runs entirely in your browser." },
  { q: "Is my data secure?", a: "Credentials are encrypted and access is role-based. You stay in control of your information." },
  { q: "Can I cancel anytime?", a: "Absolutely — plans are month-to-month with no lock-in." },
  { q: "Do you support team accounts?", a: "Yes. The Pro and Enterprise plans include multiple recruiter seats." },
];
