/*
 * src/components/dashboard/recruiterChrome.js
 * ===========================================
 * MVC ROLE: CONTROLLER helper (frontend, navigation config). Shared recruiter
 * sidebar/bottom-nav definitions + the key→route map, so every recruiter page
 * (dashboard, company, jobs…) renders the same chrome without duplicating the
 * nav arrays. Pages pass the active key and use makeGo(navigate) for routing.
 *
 * Recruiter upgrade (Sprint 11): the SIDEBAR now focuses on recruiter work —
 * Profile, Settings and Logout moved OUT of the sidebar and into the top-right
 * profile dropdown (see RecruiterProfileDropdown.jsx). Sidebar items are:
 *   Dashboard · My Company · Job Offers · Applications · Candidates · Matching ·
 *   Interviews · Notifications
 */

export const RECRUITER_ROUTES = {
  dashboard: "/dashboard",
  company: "/company/profile", // My Company
  jobs: "/jobs", // Job Offers
  applications: "/jobs", // applicants are managed per job (open a job → applicants)
  candidates: "/jobs", // candidate details open from a job's applicants list
  matching: "/jobs", // matching scores shown per job
  interviews: "/interviews",
  notifications: "/notifications",
  // Reachable from the profile dropdown (not the sidebar):
  profile: "/recruiter/profile",
  settings: "/recruiter/settings",
  // Legacy aliases kept so any older active-key still resolves.
  postings: "/jobs",
  pipeline: "/interviews",
};

/** Build a key→navigate handler; unbuilt destinations log instead of dead-link. */
export function makeGo(navigate) {
  return (key) => {
    if (RECRUITER_ROUTES[key]) navigate(RECRUITER_ROUTES[key]);
    else console.log(`navigate -> ${key} (coming in a later sprint)`);
  };
}

/** Desktop sidebar nav items; `active` is the key to highlight. */
export function recruiterNav(active) {
  return [
    { key: "dashboard", label: "Dashboard", icon: "dashboard" },
    { key: "company", label: "My Company", icon: "company" },
    { key: "jobs", label: "Job Offers", icon: "briefcase" },
    { key: "applications", label: "Applications", icon: "applications" },
    { key: "candidates", label: "Candidates", icon: "candidates" },
    { key: "matching", label: "Matching", icon: "chart" },
    { key: "interviews", label: "Interviews", icon: "calendar" },
    { key: "notifications", label: "Notifications", icon: "messages" },
  ].map((i) => ({ ...i, active: i.key === active }));
}

/** Mobile bottom-tab nav items (five most-used destinations). */
export function recruiterMobileNav(active) {
  return [
    { key: "dashboard", label: "Home", icon: "home" },
    { key: "jobs", label: "Jobs", icon: "briefcase" },
    { key: "applications", label: "Applicants", icon: "applications" },
    { key: "candidates", label: "Candidates", icon: "candidates" },
    { key: "interviews", label: "Interviews", icon: "calendar" },
  ].map((i) => ({ ...i, active: i.key === active }));
}
