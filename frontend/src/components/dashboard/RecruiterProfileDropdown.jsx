/*
 * src/components/dashboard/RecruiterProfileDropdown.jsx
 * ====================================================
 * MVC ROLE: VIEW + inline CONTROLLER (frontend). The top-right profile avatar for
 * recruiter pages. Clicking the avatar opens a dropdown card with the recruiter's
 * name/email and three actions — My Profile, Settings, Logout — which the Sprint 11
 * upgrade moved OUT of the sidebar.
 *
 * Self-contained: it reads auth state (useAuth) and navigation (useNavigate)
 * itself and fetches /recruiter/me once for the avatar image + display name, so
 * any recruiter page can drop it into DashboardLayout's `profileMenu` prop:
 *   <DashboardLayout profileMenu={<RecruiterProfileDropdown />} />
 */

import { useEffect, useRef, useState } from "react";
import { useNavigate } from "react-router-dom";

import { useAuth } from "../../context/AuthContext";
import { getMe, resolveAvatarUrl } from "../../services/recruiterApi";
import { Avatar } from "./DashboardWidgets";
import { Icon, IconLogout } from "./DashboardIcons";

export default function RecruiterProfileDropdown() {
  const { user, logout } = useAuth();
  const navigate = useNavigate();
  const [open, setOpen] = useState(false);
  const [me, setMe] = useState(null);
  const wrapRef = useRef(null);

  // One lightweight fetch for the avatar image + full name.
  useEffect(() => {
    getMe().then(setMe).catch(() => {});
  }, []);

  // Close on outside click or Escape.
  useEffect(() => {
    if (!open) return;
    const onDown = (e) => {
      if (wrapRef.current && !wrapRef.current.contains(e.target)) setOpen(false);
    };
    const onKey = (e) => e.key === "Escape" && setOpen(false);
    document.addEventListener("mousedown", onDown);
    document.addEventListener("keydown", onKey);
    return () => {
      document.removeEventListener("mousedown", onDown);
      document.removeEventListener("keydown", onKey);
    };
  }, [open]);

  const name = me?.full_name || user?.email?.split("@")[0] || "Recruiter";
  const email = me?.email || user?.email || "";
  const avatar = resolveAvatarUrl(me?.avatar_url);

  const go = (path) => {
    setOpen(false);
    navigate(path);
  };

  const onLogout = async () => {
    setOpen(false);
    await logout();
    navigate("/");
  };

  return (
    <div className="relative" ref={wrapRef}>
      <button
        onClick={() => setOpen((v) => !v)}
        className="flex items-center rounded-full outline-none ring-brand/40 focus:ring-2"
        aria-haspopup="menu"
        aria-expanded={open}
        aria-label="Open profile menu"
      >
        <Avatar name={name} src={avatar} size="h-9 w-9" />
      </button>

      {open && (
        <div
          role="menu"
          className="absolute right-0 z-50 mt-2 w-60 overflow-hidden rounded-2xl border border-gray-100 bg-white py-2 shadow-xl"
        >
          <div className="flex items-center gap-3 border-b border-gray-100 px-4 pb-3 pt-1">
            <Avatar name={name} src={avatar} size="h-10 w-10" />
            <div className="min-w-0 leading-tight">
              <p className="truncate text-sm font-bold text-ink">{name}</p>
              <p className="truncate text-xs text-muted">{email}</p>
            </div>
          </div>

          <button
            role="menuitem"
            onClick={() => go("/recruiter/profile")}
            className="flex w-full items-center gap-3 px-4 py-2.5 text-left text-sm font-semibold text-ink transition hover:bg-surface hover:text-brand"
          >
            <Icon name="person" className="h-5 w-5" /> My Profile
          </button>
          <button
            role="menuitem"
            onClick={() => go("/recruiter/settings")}
            className="flex w-full items-center gap-3 px-4 py-2.5 text-left text-sm font-semibold text-ink transition hover:bg-surface hover:text-brand"
          >
            <Icon name="settings" className="h-5 w-5" /> Settings
          </button>

          <div className="my-1 border-t border-gray-100" />

          <button
            role="menuitem"
            onClick={onLogout}
            className="flex w-full items-center gap-3 px-4 py-2.5 text-left text-sm font-semibold text-red-600 transition hover:bg-red-50"
          >
            <IconLogout className="h-5 w-5" /> Logout
          </button>
        </div>
      )}
    </div>
  );
}
