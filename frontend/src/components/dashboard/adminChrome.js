/*
 * src/components/dashboard/adminChrome.js
 * =======================================
 * MVC ROLE: CONTROLLER helper (frontend, navigation config) for the admin
 * control center. Sprint 17: "Settings" is REMOVED from the sidebar (it lives in
 * the profile dropdown / settings layout). New items: Candidates, Recruiters,
 * Applications, Matching Records, API Keys.
 */

export const ADMIN_ROUTES = {
  dashboard: "/dashboard",
  users: "/admin/users",
  candidates: "/admin/candidates",
  recruiters: "/admin/recruiters",
  companies: "/admin/companies",
  jobs: "/admin/jobs",
  applications: "/admin/applications",
  matching: "/admin/matching",
  apikeys: "/admin/settings/api-keys",
};

export const SETTINGS_ROUTES = {
  profile: "/admin/settings/profile",
  "admin-users": "/admin/settings/admin-users",
  apikeys: "/admin/settings/api-keys",
  security: "/admin/settings/security",
};

export function makeGo(navigate) {
  return (key) => {
    if (ADMIN_ROUTES[key]) navigate(ADMIN_ROUTES[key]);
    else console.log(`navigate -> ${key} (no route)`);
  };
}

export function makeSettingsGo(navigate) {
  return (key) => {
    if (SETTINGS_ROUTES[key]) navigate(SETTINGS_ROUTES[key]);
  };
}

const NAV = [
  { key: "dashboard", label: "Dashboard", icon: "dashboard" },
  { key: "users", label: "Users", icon: "candidates" },
  { key: "candidates", label: "Candidates", icon: "person" },
  { key: "recruiters", label: "Recruiters", icon: "personSearch" },
  { key: "companies", label: "Companies", icon: "company" },
  { key: "jobs", label: "Jobs", icon: "briefcase" },
  { key: "applications", label: "Applications", icon: "applications" },
  { key: "matching", label: "Matching Records", icon: "chart" },
  { key: "apikeys", label: "API Keys", icon: "link" },
];

export function adminNav(active) {
  return NAV.map((i) => ({ ...i, active: i.key === active }));
}

export function adminMobileNav(active) {
  // A compact subset for the mobile bottom bar.
  return [
    { key: "dashboard", label: "Home", icon: "home" },
    { key: "users", label: "Users", icon: "candidates" },
    { key: "jobs", label: "Jobs", icon: "briefcase" },
    { key: "companies", label: "Companies", icon: "company" },
    { key: "matching", label: "Matching", icon: "chart" },
  ].map((i) => ({ ...i, active: i.key === active }));
}

export const SETTINGS_NAV = [
  { key: "profile", label: "My Profile", icon: "person" },
  { key: "admin-users", label: "Admin Users", icon: "candidates" },
  { key: "apikeys", label: "API Keys", icon: "link" },
  { key: "security", label: "Security", icon: "settings" },
];
