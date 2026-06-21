/*
 * src/components/dashboard/candidateChrome.js
 * ===========================================
 * MVC ROLE: CONTROLLER helper (frontend, navigation config). Shared candidate
 * sidebar/bottom-nav definitions + key->route map, so candidate pages render the
 * same chrome without duplicating nav arrays.
 *
 * Sprint 12 change: the SIDEBAR now focuses on the candidate's core work —
 * Profile, Settings and Logout moved OUT of the sidebar and into the top-right
 * profile dropdown (see CandidateProfileDropdown.jsx). The sidebar items are:
 *   Dashboard · Recommended Jobs · My Applications · CV / Resume · Interviews · Notifications
 */

export const CANDIDATE_ROUTES = {
  dashboard: "/dashboard",
  jobs: "/recommendations", // Recommended Jobs
  applications: "/applications/me",
  cv: "/cv",
  interviews: "/interviews",
  notifications: "/notifications",
  // Reachable from the profile dropdown (not the sidebar):
  profile: "/candidate/profile",
  settings: "/candidate/settings",
};

export function makeGo(navigate) {
  return (key) => {
    if (CANDIDATE_ROUTES[key]) navigate(CANDIDATE_ROUTES[key]);
    else console.log(`navigate -> ${key} (coming in a later sprint)`);
  };
}

/** Desktop sidebar nav — core candidate work only (no profile/settings/logout). */
export function candidateNav(active) {
  return [
    { key: "dashboard", label: "Dashboard", icon: "dashboard" },
    { key: "jobs", label: "Recommended Jobs", icon: "briefcase" },
    { key: "applications", label: "My Applications", icon: "applications" },
    { key: "cv", label: "CV / Resume", icon: "cv" },
    { key: "interviews", label: "Interviews", icon: "calendar" },
    { key: "notifications", label: "Notifications", icon: "messages" },
  ].map((i) => ({ ...i, active: i.key === active }));
}

/** Mobile bottom-tab nav — the five most-used candidate destinations. */
export function candidateMobileNav(active) {
  return [
    { key: "dashboard", label: "Home", icon: "home" },
    { key: "jobs", label: "Jobs", icon: "briefcase" },
    { key: "applications", label: "Applications", icon: "applications" },
    { key: "cv", label: "CV", icon: "cv" },
    { key: "interviews", label: "Interviews", icon: "calendar" },
  ].map((i) => ({ ...i, active: i.key === active }));
}
