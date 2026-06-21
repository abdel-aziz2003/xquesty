/*
 * src/components/dashboard/DashboardLayout.jsx
 * ===========================================
 * MVC ROLE: VIEW / layout (frontend). The shared "app shell" that wraps BOTH
 * role dashboards so candidate and recruiter screens share one chrome:
 *   - desktop (lg+):  fixed left SIDEBAR (260px) + fixed TOP BAR + content
 *   - mobile (<lg):   sticky TOP BAR (hamburger + logo) + slide-over drawer
 *                     + fixed BOTTOM TAB BAR
 *
 * It is fully driven by props so each page supplies its own navigation, user
 * card, search placeholder and (optionally) a sidebar call-to-action button
 * (used by the recruiter dashboard's "+ Post a Job"). The small piece of state
 * it owns — whether the mobile drawer is open — makes it a thin View-local
 * controller; all real navigation/logout actions are passed in from the page.
 *
 * Reflects the approved Stitch desktop + mobile dashboard mockups.
 */

import { useState } from "react";

import {
  Icon,
  IconClose,
  IconLogout,
  IconMenu,
  IconPlus,
  IconSearch,
} from "./DashboardIcons";
import { Avatar } from "./DashboardWidgets";
import NotificationBell from "./NotificationBell";

/** XQuesty logo lockup (violet square + wordmark + role subtitle). */
function Logo({ subtitle }) {
  return (
    <div className="flex items-center gap-3">
      <span className="grid h-10 w-10 place-items-center rounded-xl bg-brand text-xl font-black text-white">
        X
      </span>
      <div className="leading-tight">
        <h1 className="text-xl font-black tracking-tight text-brand">XQuesty</h1>
        {subtitle && <p className="text-xs font-medium text-muted">{subtitle}</p>}
      </div>
    </div>
  );
}

/** A single sidebar / drawer nav link. */
function NavLink({ item, onNavigate }) {
  return (
    <button
      onClick={() => onNavigate(item)}
      className={`flex w-full items-center gap-3 rounded-xl px-4 py-3 text-left text-sm font-semibold transition-colors ${
        item.active
          ? "bg-brand/10 text-brand"
          : "text-muted hover:bg-surface hover:text-brand"
      }`}
    >
      <Icon name={item.icon} className="h-5 w-5" />
      {item.label}
    </button>
  );
}

/** The vertical nav list + optional CTA + user card (shared by sidebar/drawer). */
function NavBody({ subtitle, nav, sidebarCta, user, onNavigate, onLogout, showLogout = true }) {
  return (
    <>
      <div className="px-2">
        <Logo subtitle={subtitle} />
      </div>

      {sidebarCta && (
        <button
          onClick={sidebarCta.onClick}
          className="mt-6 flex items-center justify-center gap-2 rounded-full bg-brand px-4 py-2.5 text-sm font-bold text-white shadow-md shadow-brand/20 transition hover:bg-brand-dark"
        >
          <IconPlus className="h-5 w-5" /> {sidebarCta.label}
        </button>
      )}

      <nav className="mt-6 flex-1 space-y-1">
        {nav.map((item) => (
          <NavLink key={item.key} item={item} onNavigate={onNavigate} />
        ))}
      </nav>

      <div className="mt-auto border-t border-gray-100 pt-4">
        <div className="flex items-center gap-3 rounded-xl px-2 py-2">
          <Avatar name={user.name} src={user.avatarUrl} />
          <div className="min-w-0 flex-1 leading-tight">
            <p className="truncate text-sm font-bold text-ink">{user.name}</p>
            <p className="truncate text-xs text-muted">{user.roleLabel}</p>
          </div>
          {/* Logout stays in the sidebar ONLY when no top-bar profile dropdown is
              supplied. Candidate pages move logout into that dropdown (Sprint 12). */}
          {showLogout && (
            <button
              onClick={onLogout}
              title="Log out"
              className="grid h-9 w-9 place-items-center rounded-lg text-muted transition hover:bg-surface hover:text-brand"
            >
              <IconLogout className="h-5 w-5" />
            </button>
          )}
        </div>
      </div>
    </>
  );
}

export default function DashboardLayout({
  title = "Dashboard",
  subtitle,
  searchPlaceholder = "Search…",
  nav = [],
  mobileNav = [],
  sidebarCta,
  user = { name: "", roleLabel: "" },
  onNavigate = () => {},
  onLogout = () => {},
  profileMenu = null, // optional top-right dropdown node (Sprint 12 candidate)
  children,
}) {
  const [drawerOpen, setDrawerOpen] = useState(false);
  // When a profile dropdown is supplied, it owns Logout/My Profile/Settings, so
  // the sidebar drops its logout button and the top bar shows the dropdown
  // instead of a bare avatar.
  const topRight = profileMenu || <Avatar name={user.name} src={user.avatarUrl} size="h-9 w-9" />;

  // Wrap navigation so tapping a drawer link also closes the drawer.
  const handleNavigate = (item) => {
    setDrawerOpen(false);
    onNavigate(item);
  };

  return (
    <div className="min-h-screen bg-surface">
      {/* ---- Desktop sidebar (lg+) ------------------------------------ */}
      <aside className="fixed left-0 top-0 z-20 hidden h-screen w-64 flex-col overflow-y-auto border-r border-gray-100 bg-white px-4 py-6 lg:flex">
        <NavBody
          subtitle={subtitle}
          nav={nav}
          sidebarCta={sidebarCta}
          user={user}
          onNavigate={handleNavigate}
          onLogout={onLogout}
          showLogout={!profileMenu}
        />
      </aside>

      {/* ---- Desktop top bar (lg+) ------------------------------------ */}
      <header className="fixed left-64 right-0 top-0 z-10 hidden h-16 items-center justify-between border-b border-gray-100 bg-white px-8 lg:flex">
        <h2 className="text-lg font-bold text-ink">{title}</h2>
        <div className="flex items-center gap-4">
          <div className="relative w-72">
            <IconSearch className="absolute left-3 top-1/2 h-5 w-5 -translate-y-1/2 text-muted" />
            <input
              type="text"
              placeholder={searchPlaceholder}
              className="w-full rounded-full bg-surface py-2 pl-10 pr-4 text-sm text-ink outline-none focus:ring-2 focus:ring-brand/40"
            />
          </div>
          <NotificationBell />
          {topRight}
        </div>
      </header>

      {/* ---- Mobile top bar (<lg) ------------------------------------- */}
      <header className="fixed left-0 right-0 top-0 z-20 flex h-16 items-center justify-between border-b border-gray-100 bg-white px-4 lg:hidden">
        <button
          onClick={() => setDrawerOpen(true)}
          className="grid h-10 w-10 place-items-center rounded-lg text-muted hover:bg-surface"
          aria-label="Open menu"
        >
          <IconMenu className="h-6 w-6" />
        </button>
        <Logo />
        <div className="flex items-center gap-2">
          <NotificationBell />
          {topRight}
        </div>
      </header>

      {/* ---- Mobile slide-over drawer --------------------------------- */}
      {drawerOpen && (
        <div className="fixed inset-0 z-40 lg:hidden">
          <div
            className="absolute inset-0 bg-black/40"
            onClick={() => setDrawerOpen(false)}
          />
          <aside className="absolute left-0 top-0 flex h-full w-72 flex-col overflow-y-auto bg-white px-4 py-6 shadow-xl">
            <button
              onClick={() => setDrawerOpen(false)}
              className="absolute right-3 top-4 grid h-9 w-9 place-items-center rounded-lg text-muted hover:bg-surface"
              aria-label="Close menu"
            >
              <IconClose className="h-6 w-6" />
            </button>
            <NavBody
              subtitle={subtitle}
              nav={nav}
              sidebarCta={sidebarCta}
              user={user}
              onNavigate={handleNavigate}
              onLogout={onLogout}
              showLogout={!profileMenu}
            />
          </aside>
        </div>
      )}

      {/* ---- Main content -------------------------------------------- */}
      <main className="px-4 pb-28 pt-20 sm:px-6 lg:ml-64 lg:px-10 lg:pb-12 lg:pt-24">
        {children}
      </main>

      {/* ---- Mobile bottom tab bar (<lg) ------------------------------ */}
      <nav className="fixed bottom-0 left-0 right-0 z-20 flex h-16 items-center justify-around border-t border-gray-100 bg-white lg:hidden">
        {mobileNav.map((item) => (
          <button
            key={item.key}
            onClick={() => onNavigate(item)}
            className={`flex flex-1 flex-col items-center gap-0.5 py-2 text-[11px] font-semibold ${
              item.active ? "text-brand" : "text-muted"
            }`}
          >
            <Icon name={item.icon} className="h-5 w-5" />
            {item.label}
          </button>
        ))}
      </nav>
    </div>
  );
}
