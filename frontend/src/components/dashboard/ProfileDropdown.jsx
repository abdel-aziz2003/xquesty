/*
 * src/components/dashboard/ProfileDropdown.jsx
 * ============================================
 * MVC ROLE: VIEW + inline CONTROLLER. The top-right avatar menu (Sprint 17):
 * clicking the avatar opens My Profile / Settings / Logout. Passed into
 * DashboardLayout via its `profileMenu` slot, so Settings leaves the sidebar.
 */

import { useEffect, useRef, useState } from "react";
import { useNavigate } from "react-router-dom";

import { Icon, IconLogout } from "./DashboardIcons";
import { Avatar } from "./DashboardWidgets";

export default function ProfileDropdown({ user = {}, onLogout = () => {} }) {
  const navigate = useNavigate();
  const [open, setOpen] = useState(false);
  const ref = useRef(null);

  useEffect(() => {
    function onDoc(e) {
      if (ref.current && !ref.current.contains(e.target)) setOpen(false);
    }
    document.addEventListener("mousedown", onDoc);
    return () => document.removeEventListener("mousedown", onDoc);
  }, []);

  const go = (path) => {
    setOpen(false);
    navigate(path);
  };

  return (
    <div className="relative" ref={ref}>
      <button onClick={() => setOpen((o) => !o)} className="rounded-full" aria-label="Account menu">
        <Avatar name={user.name} src={user.avatarUrl} size="h-9 w-9" />
      </button>
      {open && (
        <div className="absolute right-0 z-50 mt-2 w-56 overflow-hidden rounded-2xl border border-gray-100 bg-white py-2 shadow-xl">
          <div className="flex items-center gap-3 px-4 py-2">
            <Avatar name={user.name} src={user.avatarUrl} size="h-9 w-9" />
            <div className="min-w-0 leading-tight">
              <p className="truncate text-sm font-bold text-ink">{user.name || "Admin"}</p>
              <p className="truncate text-xs text-muted">{user.roleLabel || "Administrator"}</p>
            </div>
          </div>
          <div className="my-1 border-t border-gray-100" />
          <button
            onClick={() => go("/admin/settings/profile")}
            className="flex w-full items-center gap-3 px-4 py-2.5 text-left text-sm font-semibold text-ink hover:bg-surface"
          >
            <Icon name="person" className="h-5 w-5 text-muted" /> My Profile
          </button>
          <button
            onClick={() => go("/admin/settings/profile")}
            className="flex w-full items-center gap-3 px-4 py-2.5 text-left text-sm font-semibold text-ink hover:bg-surface"
          >
            <Icon name="settings" className="h-5 w-5 text-muted" /> Settings
          </button>
          <div className="my-1 border-t border-gray-100" />
          <button
            onClick={() => { setOpen(false); onLogout(); }}
            className="flex w-full items-center gap-3 px-4 py-2.5 text-left text-sm font-semibold text-red-600 hover:bg-red-50"
          >
            <IconLogout className="h-5 w-5" /> Logout
          </button>
        </div>
      )}
    </div>
  );
}
