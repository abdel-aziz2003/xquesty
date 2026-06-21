/*
 * src/components/admin/AdminShell.jsx
 * ===================================
 * MVC ROLE: VIEW/layout (frontend). Thin wrapper around DashboardLayout that
 * applies the admin sidebar (no Settings) + the ProfileDropdown top-right menu.
 * Every admin control-center page renders inside it.
 */

import { useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";

import { useAuth } from "../../context/AuthContext";
import DashboardLayout from "../dashboard/DashboardLayout";
import ProfileDropdown from "../dashboard/ProfileDropdown";
import { adminMobileNav, adminNav, makeGo } from "../dashboard/adminChrome";
import { getMyProfile } from "../../services/adminProfileApi";
import { resolveAvatar } from "../../utils/avatars";

export default function AdminShell({ active, title, search = "Search…", children }) {
  const { user, logout } = useAuth();
  const navigate = useNavigate();
  const go = makeGo(navigate);
  const [me, setMe] = useState({ full_name: null, avatar_url: null });

  useEffect(() => {
    getMyProfile().then(setMe).catch(() => {});
  }, []);

  const onLogout = async () => {
    await logout();
    navigate("/");
  };

  const display = {
    name: me.full_name || user?.email?.split("@")[0] || "Admin",
    roleLabel: "Administrator",
    avatarUrl: resolveAvatar({ avatarUrl: me.avatar_url, role: "admin", gender: me.gender }),
  };

  return (
    <DashboardLayout
      title={title}
      subtitle="Admin"
      searchPlaceholder={search}
      nav={adminNav(active)}
      mobileNav={adminMobileNav(active)}
      user={display}
      onNavigate={(item) => go(item.key)}
      onLogout={onLogout}
      profileMenu={<ProfileDropdown user={display} onLogout={onLogout} />}
    >
      {children}
    </DashboardLayout>
  );
}
