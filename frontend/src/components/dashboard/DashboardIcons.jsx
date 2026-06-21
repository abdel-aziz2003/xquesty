/*
 * src/components/dashboard/DashboardIcons.jsx
 * ===========================================
 * MVC ROLE: VIEW helper (frontend, presentational). Hand-written inline SVG
 * icons for the candidate & recruiter dashboards — no icon library, no image
 * files. Mirrors the convention established in landing/Icons.jsx so the whole
 * app draws icons the same way.
 *
 * Usage:
 *   1. Data-driven:  <Icon name="briefcase" className="h-5 w-5" />
 *      (nav/quick-action data stores icon NAMES as strings)
 *   2. Filled state: <IconCheckCircle /> (checklist done) vs <IconCircle /> (todo)
 *
 * Every icon inherits color from surrounding text (stroke: currentColor), so
 * text-brand / text-accent / text-muted recolor them for free.
 */

// Attributes shared by every stroked icon's <svg>.
const COMMON = {
  fill: "none",
  stroke: "currentColor",
  strokeWidth: 2,
  strokeLinecap: "round",
  strokeLinejoin: "round",
  "aria-hidden": true,
};

// The drawing (inner paths) for each named icon. Keyed by the string names used
// in the dashboard nav / quick-action / stat data.
const ICONS = {
  // --- navigation -------------------------------------------------------
  dashboard: (<><rect x="3" y="3" width="7" height="9" rx="1" /><rect x="14" y="3" width="7" height="5" rx="1" /><rect x="14" y="12" width="7" height="9" rx="1" /><rect x="3" y="16" width="7" height="5" rx="1" /></>),
  applications: (<><path d="M9 5H7a2 2 0 0 0-2 2v12a2 2 0 0 0 2 2h10a2 2 0 0 0 2-2V7a2 2 0 0 0-2-2h-2" /><rect x="9" y="3" width="6" height="4" rx="1" /><path d="m9 14 2 2 4-4" /></>),
  briefcase: (<><rect x="2" y="7" width="20" height="14" rx="2" /><path d="M16 7V5a2 2 0 0 0-2-2h-4a2 2 0 0 0-2 2v2" /><path d="M2 13h20" /></>),
  person: (<><circle cx="12" cy="8" r="4" /><path d="M4 21v-1a6 6 0 0 1 6-6h4a6 6 0 0 1 6 6v1" /></>),
  cv: (<><path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z" /><path d="M14 2v6h6" /><path d="M16 13H8" /><path d="M16 17H8" /><path d="M10 9H8" /></>),
  messages: (<><path d="M21 15a2 2 0 0 1-2 2H7l-4 4V5a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2z" /></>),
  settings: (<><circle cx="12" cy="12" r="3" /><path d="M19.4 15a1.65 1.65 0 0 0 .33 1.82l.06.06a2 2 0 1 1-2.83 2.83l-.06-.06a1.65 1.65 0 0 0-1.82-.33 1.65 1.65 0 0 0-1 1.51V21a2 2 0 0 1-4 0v-.09A1.65 1.65 0 0 0 9 19.4a1.65 1.65 0 0 0-1.82.33l-.06.06a2 2 0 1 1-2.83-2.83l.06-.06a1.65 1.65 0 0 0 .33-1.82 1.65 1.65 0 0 0-1.51-1H3a2 2 0 0 1 0-4h.09A1.65 1.65 0 0 0 4.6 9a1.65 1.65 0 0 0-.33-1.82l-.06-.06a2 2 0 1 1 2.83-2.83l.06.06a1.65 1.65 0 0 0 1.82.33H9a1.65 1.65 0 0 0 1-1.51V3a2 2 0 0 1 4 0v.09a1.65 1.65 0 0 0 1 1.51 1.65 1.65 0 0 0 1.82-.33l.06-.06a2 2 0 1 1 2.83 2.83l-.06.06a1.65 1.65 0 0 0-.33 1.82V9a1.65 1.65 0 0 0 1.51 1H21a2 2 0 0 1 0 4h-.09a1.65 1.65 0 0 0-1.51 1z" /></>),
  pipeline: (<><rect x="3" y="4" width="5" height="16" rx="1" /><rect x="10" y="4" width="5" height="11" rx="1" /><rect x="17" y="4" width="4" height="7" rx="1" /></>),
  candidates: (<><path d="M16 21v-2a4 4 0 0 0-4-4H6a4 4 0 0 0-4 4v2" /><circle cx="9" cy="7" r="4" /><path d="M22 21v-2a4 4 0 0 0-3-3.87" /><path d="M16 3.13a4 4 0 0 1 0 7.75" /></>),
  company: (<><path d="M3 21h18" /><path d="M5 21V5a2 2 0 0 1 2-2h6a2 2 0 0 1 2 2v16" /><path d="M19 21V11a2 2 0 0 0-2-2h-2" /><path d="M9 7h2" /><path d="M9 11h2" /><path d="M9 15h2" /></>),
  home: (<><path d="M3 10.5 12 3l9 7.5" /><path d="M5 9.5V21h14V9.5" /></>),

  // --- stat / status icons ---------------------------------------------
  eye: (<><path d="M2 12s3.5-7 10-7 10 7 10 7-3.5 7-10 7-10-7-10-7Z" /><circle cx="12" cy="12" r="3" /></>),
  calendar: (<><rect x="3" y="4" width="18" height="18" rx="2" /><path d="M16 2v4" /><path d="M8 2v4" /><path d="M3 10h18" /></>),
  award: (<><circle cx="12" cy="8" r="6" /><path d="M8.21 13.89 7 22l5-3 5 3-1.21-8.11" /></>),
  chart: (<><path d="M3 3v18h18" /><path d="M7 16v-5" /><path d="M12 16V8" /><path d="M17 16V7" /></>),

  // --- quick actions ----------------------------------------------------
  upload: (<><path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4" /><path d="m17 8-5-5-5 5" /><path d="M12 3v12" /></>),
  edit: (<><path d="M12 20h9" /><path d="M16.5 3.5a2.12 2.12 0 0 1 3 3L7 19l-4 1 1-4Z" /></>),
  skills: (<><path d="M12 3l1.9 5.1L19 10l-5.1 1.9L12 17l-1.9-5.1L5 10l5.1-1.9z" /><path d="M19 3v4" /><path d="M21 5h-4" /></>),
  postAdd: (<><path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z" /><path d="M14 2v6h6" /><path d="M12 12v6" /><path d="M9 15h6" /></>),
  personSearch: (<><circle cx="10" cy="8" r="4" /><path d="M4 21v-1a6 6 0 0 1 6-6h1" /><circle cx="17" cy="16" r="3" /><path d="m21 20-1.5-1.5" /></>),

  // --- company profile --------------------------------------------------
  globe: (<><circle cx="12" cy="12" r="10" /><path d="M2 12h20" /><path d="M12 2a15.3 15.3 0 0 1 0 20 15.3 15.3 0 0 1 0-20Z" /></>),
  mapPin: (<><path d="M20 10c0 6-8 12-8 12s-8-6-8-12a8 8 0 0 1 16 0Z" /><circle cx="12" cy="10" r="3" /></>),
  linkedin: (<><rect x="2" y="2" width="20" height="20" rx="2" /><path d="M7 10v7" /><path d="M7 7v.01" /><path d="M11 17v-4a2 2 0 0 1 4 0v4" /><path d="M11 13v4" /></>),
  link: (<><path d="M10 13a5 5 0 0 0 7.07 0l2-2a5 5 0 0 0-7.07-7.07l-1 1" /><path d="M14 11a5 5 0 0 0-7.07 0l-2 2a5 5 0 0 0 7.07 7.07l1-1" /></>),
};

/** Data-driven icon: pick by name. Falls back to "dashboard" if unknown. */
export function Icon({ name, className = "h-5 w-5" }) {
  return (
    <svg viewBox="0 0 24 24" className={className} {...COMMON}>
      {ICONS[name] || ICONS.dashboard}
    </svg>
  );
}

// --- Named chrome icons used directly ------------------------------------
export const IconSearch = ({ className = "h-5 w-5" }) => (
  <svg viewBox="0 0 24 24" className={className} {...COMMON}><circle cx="11" cy="11" r="8" /><path d="m21 21-4.3-4.3" /></svg>
);
export const IconBell = ({ className = "h-5 w-5" }) => (
  <svg viewBox="0 0 24 24" className={className} {...COMMON}><path d="M6 8a6 6 0 0 1 12 0c0 7 3 9 3 9H3s3-2 3-9" /><path d="M10.3 21a1.94 1.94 0 0 0 3.4 0" /></svg>
);
export const IconMenu = ({ className = "h-6 w-6" }) => (
  <svg viewBox="0 0 24 24" className={className} {...COMMON}><path d="M4 6h16" /><path d="M4 12h16" /><path d="M4 18h16" /></svg>
);
export const IconClose = ({ className = "h-6 w-6" }) => (
  <svg viewBox="0 0 24 24" className={className} {...COMMON}><path d="M18 6 6 18" /><path d="M6 6l12 12" /></svg>
);
export const IconLogout = ({ className = "h-5 w-5" }) => (
  <svg viewBox="0 0 24 24" className={className} {...COMMON}><path d="M9 21H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h4" /><path d="m16 17 5-5-5-5" /><path d="M21 12H9" /></svg>
);
export const IconArrowRight = ({ className = "h-4 w-4" }) => (
  <svg viewBox="0 0 24 24" className={className} {...COMMON}><path d="M5 12h14" /><path d="m12 5 7 7-7 7" /></svg>
);
export const IconTrendUp = ({ className = "h-4 w-4" }) => (
  <svg viewBox="0 0 24 24" className={className} {...COMMON}><path d="M22 7 13.5 15.5 8.5 10.5 2 17" /><path d="M16 7h6v6" /></svg>
);
export const IconPlus = ({ className = "h-5 w-5" }) => (
  <svg viewBox="0 0 24 24" className={className} {...COMMON}><path d="M12 5v14" /><path d="M5 12h14" /></svg>
);
export const IconMore = ({ className = "h-4 w-4" }) => (
  <svg viewBox="0 0 24 24" className={className} {...COMMON}><circle cx="5" cy="12" r="1" /><circle cx="12" cy="12" r="1" /><circle cx="19" cy="12" r="1" /></svg>
);
/** Filled check used for COMPLETED checklist items. */
export const IconCheckCircle = ({ className = "h-5 w-5" }) => (
  <svg viewBox="0 0 24 24" className={className} fill="currentColor" aria-hidden>
    <path d="M12 2a10 10 0 1 0 0 20 10 10 0 0 0 0-20Zm-1.1 14.2-3.6-3.6 1.4-1.4 2.2 2.2 4.9-4.9 1.4 1.4-6.3 6.3Z" />
  </svg>
);
/** Empty circle used for INCOMPLETE checklist items. */
export const IconCircle = ({ className = "h-5 w-5" }) => (
  <svg viewBox="0 0 24 24" className={className} {...COMMON}><circle cx="12" cy="12" r="9" /></svg>
);
