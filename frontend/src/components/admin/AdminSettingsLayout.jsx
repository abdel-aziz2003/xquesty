/*
 * src/components/admin/AdminSettingsLayout.jsx
 * ============================================
 * MVC ROLE: VIEW/layout (frontend). The dedicated admin SETTINGS area with its
 * OWN secondary sidebar (My Profile / Admin Users / API Keys / Security) and a
 * "← Back to dashboard" link — visually separate from the main admin sidebar.
 */

import { useNavigate } from "react-router-dom";

import { useAuth } from "../../context/AuthContext";
import { Icon, IconLogout } from "../dashboard/DashboardIcons";
import { SETTINGS_NAV, makeSettingsGo } from "../dashboard/adminChrome";

function Logo() {
  return (
    <div className="flex items-center gap-3">
      <span className="grid h-9 w-9 place-items-center rounded-xl bg-brand text-lg font-black text-white">X</span>
      <div className="leading-tight">
        <h1 className="text-lg font-black tracking-tight text-brand">XQuesty</h1>
        <p className="text-xs font-medium text-muted">Settings</p>
      </div>
    </div>
  );
}

export default function AdminSettingsLayout({ active, title, children }) {
  const navigate = useNavigate();
  const { logout } = useAuth();
  const go = makeSettingsGo(navigate);

  const onLogout = async () => {
    await logout();
    navigate("/");
  };

  return (
    <div className="min-h-screen bg-surface">
      {/* Secondary settings sidebar */}
      <aside className="fixed left-0 top-0 z-20 hidden h-screen w-64 flex-col overflow-y-auto border-r border-gray-100 bg-white px-4 py-6 lg:flex">
        <div className="px-2"><Logo /></div>
        <button
          onClick={() => navigate("/dashboard")}
          className="mt-6 flex items-center gap-2 rounded-xl px-4 py-2.5 text-sm font-semibold text-muted transition hover:bg-surface hover:text-brand"
        >
          <span className="text-lg leading-none">←</span> Back to dashboard
        </button>
        <p className="mt-4 px-4 text-[11px] font-bold uppercase tracking-wide text-muted">Settings</p>
        <nav className="mt-2 flex-1 space-y-1">
          {SETTINGS_NAV.map((item) => (
            <button
              key={item.key}
              onClick={() => go(item.key)}
              className={`flex w-full items-center gap-3 rounded-xl px-4 py-3 text-left text-sm font-semibold transition-colors ${
                item.key === active ? "bg-brand/10 text-brand" : "text-muted hover:bg-surface hover:text-brand"
              }`}
            >
              <Icon name={item.icon} className="h-5 w-5" />
              {item.label}
            </button>
          ))}
        </nav>
        <button
          onClick={onLogout}
          className="mt-auto flex items-center gap-3 rounded-xl px-4 py-3 text-left text-sm font-semibold text-red-600 hover:bg-red-50"
        >
          <IconLogout className="h-5 w-5" /> Logout
        </button>
      </aside>

      {/* Top bar (mobile shows settings nav inline) */}
      <header className="fixed left-0 right-0 top-0 z-10 flex h-16 items-center justify-between border-b border-gray-100 bg-white px-4 lg:left-64 lg:px-8">
        <h2 className="text-lg font-bold text-ink">{title}</h2>
        <button onClick={() => navigate("/dashboard")} className="text-sm font-semibold text-brand hover:underline lg:hidden">
          ← Dashboard
        </button>
      </header>

      {/* Mobile settings tabs */}
      <div className="fixed left-0 right-0 top-16 z-10 flex gap-1 overflow-x-auto border-b border-gray-100 bg-white px-3 py-2 lg:hidden">
        {SETTINGS_NAV.map((item) => (
          <button
            key={item.key}
            onClick={() => go(item.key)}
            className={`whitespace-nowrap rounded-full px-3 py-1.5 text-xs font-semibold ${
              item.key === active ? "bg-brand text-white" : "bg-surface text-muted"
            }`}
          >
            {item.label}
          </button>
        ))}
      </div>

      <main className="px-4 pb-16 pt-32 sm:px-6 lg:ml-64 lg:px-10 lg:pt-24">
        {children}
      </main>
    </div>
  );
}
