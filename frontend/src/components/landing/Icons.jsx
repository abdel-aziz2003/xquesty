/*
 * src/components/landing/Icons.jsx
 * ================================
 * Hand-written inline SVG icons (no icon library, no image files).
 *
 * Two ways to use them:
 *   1. Data-driven:  <Icon name="match" className="h-6 w-6" />
 *      (the section content in landingContent.js stores icon NAMES as strings)
 *   2. Directly:     <IconMenu />, <IconClose />, <IconArrowRight />, <IconCheck />
 *
 * Every icon inherits its color from the surrounding text (`stroke:
 * currentColor`), so `text-brand` / `text-accent` etc. recolor them for free.
 */

// Attributes shared by every icon's <svg>.
const COMMON = {
  fill: "none",
  stroke: "currentColor",
  strokeWidth: 2,
  strokeLinecap: "round",
  strokeLinejoin: "round",
  "aria-hidden": true,
};

// The drawing (inner <path>/<circle>) for each named icon.
const ICONS = {
  match: (<><path d="M9 17H7A5 5 0 0 1 7 7h2" /><path d="M15 7h2a5 5 0 1 1 0 10h-2" /><path d="M8 12h8" /></>),
  cv: (<><path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z" /><path d="M14 2v6h6" /><path d="M16 13H8" /><path d="M16 17H8" /><path d="M10 9H8" /></>),
  search: (<><circle cx="11" cy="11" r="8" /><path d="m21 21-4.3-4.3" /></>),
  interview: (<><path d="M21 15a2 2 0 0 1-2 2H7l-4 4V5a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2z" /></>),
  bell: (<><path d="M6 8a6 6 0 0 1 12 0c0 7 3 9 3 9H3s3-2 3-9" /><path d="M10.3 21a1.94 1.94 0 0 0 3.4 0" /></>),
  shield: (<><path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10" /></>),
  target: (<><circle cx="12" cy="12" r="10" /><circle cx="12" cy="12" r="6" /><circle cx="12" cy="12" r="2" /></>),
  bolt: (<><path d="M13 2 3 14h9l-1 8 10-12h-9z" /></>),
  chart: (<><path d="M3 3v18h18" /><path d="M7 16v-5" /><path d="M12 16V8" /><path d="M17 16V7" /></>),
  sparkles: (<><path d="M12 3l1.9 5.1L19 10l-5.1 1.9L12 17l-1.9-5.1L5 10l5.1-1.9z" /><path d="M19 3v4" /><path d="M21 5h-4" /></>),
  users: (<><path d="M16 21v-2a4 4 0 0 0-4-4H6a4 4 0 0 0-4 4v2" /><circle cx="9" cy="7" r="4" /><path d="M22 21v-2a4 4 0 0 0-3-3.87" /><path d="M16 3.13a4 4 0 0 1 0 7.75" /></>),
  briefcase: (<><rect x="2" y="7" width="20" height="14" rx="2" /><path d="M16 7V5a2 2 0 0 0-2-2h-4a2 2 0 0 0-2 2v2" /></>),
  clock: (<><circle cx="12" cy="12" r="10" /><path d="M12 6v6l4 2" /></>),
};

/** Data-driven icon: pick by name. Falls back to "sparkles" if unknown. */
export function Icon({ name, className = "h-6 w-6" }) {
  return (
    <svg viewBox="0 0 24 24" className={className} {...COMMON}>
      {ICONS[name] || ICONS.sparkles}
    </svg>
  );
}

// --- Named UI icons used directly in the chrome -------------------------
export const IconMenu = ({ className = "h-6 w-6" }) => (
  <svg viewBox="0 0 24 24" className={className} {...COMMON}><path d="M4 6h16" /><path d="M4 12h16" /><path d="M4 18h16" /></svg>
);
export const IconClose = ({ className = "h-6 w-6" }) => (
  <svg viewBox="0 0 24 24" className={className} {...COMMON}><path d="M18 6 6 18" /><path d="M6 6l12 12" /></svg>
);
export const IconChevronDown = ({ className = "h-5 w-5" }) => (
  <svg viewBox="0 0 24 24" className={className} {...COMMON}><path d="m6 9 6 6 6-6" /></svg>
);
export const IconArrowRight = ({ className = "h-5 w-5" }) => (
  <svg viewBox="0 0 24 24" className={className} {...COMMON}><path d="M5 12h14" /><path d="m12 5 7 7-7 7" /></svg>
);
export const IconCheck = ({ className = "h-5 w-5" }) => (
  <svg viewBox="0 0 24 24" className={className} {...COMMON}><path d="M20 6 9 17l-5-5" /></svg>
);
export const IconMail = ({ className = "h-5 w-5" }) => (
  <svg viewBox="0 0 24 24" className={className} {...COMMON}><rect x="2" y="4" width="20" height="16" rx="2" /><path d="m22 7-10 6L2 7" /></svg>
);
export const IconLock = ({ className = "h-5 w-5" }) => (
  <svg viewBox="0 0 24 24" className={className} {...COMMON}><rect x="3" y="11" width="18" height="11" rx="2" /><path d="M7 11V7a5 5 0 0 1 10 0v4" /></svg>
);
export const IconUser = ({ className = "h-5 w-5" }) => (
  <svg viewBox="0 0 24 24" className={className} {...COMMON}><path d="M19 21v-2a4 4 0 0 0-4-4H9a4 4 0 0 0-4 4v2" /><circle cx="12" cy="7" r="4" /></svg>
);
export const IconEye = ({ className = "h-5 w-5" }) => (
  <svg viewBox="0 0 24 24" className={className} {...COMMON}><path d="M2 12s3.5-7 10-7 10 7 10 7-3.5 7-10 7-10-7-10-7Z" /><circle cx="12" cy="12" r="3" /></svg>
);
export const IconEyeOff = ({ className = "h-5 w-5" }) => (
  <svg viewBox="0 0 24 24" className={className} {...COMMON}><path d="M9.9 4.2A10.9 10.9 0 0 1 12 4c6.5 0 10 7 10 7a18.5 18.5 0 0 1-3 3.9" /><path d="M6.1 6.1A18.5 18.5 0 0 0 2 11s3.5 7 10 7a10.9 10.9 0 0 0 4-.7" /><path d="M3 3l18 18" /></svg>
);
