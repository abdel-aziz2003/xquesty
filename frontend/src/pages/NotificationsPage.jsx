/*
 * src/pages/NotificationsPage.jsx
 * ===============================
 * MVC ROLE: VIEW (frontend) + inline CONTROLLER. Role-aware notifications feed.
 * Loads notifications; clicking a row marks it read; "Mark all as read" clears
 * them. Route /notifications.
 */

import { useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";

import { useAuth } from "../context/AuthContext";
import DashboardLayout from "../components/dashboard/DashboardLayout";
import CandidateProfileDropdown from "../components/dashboard/CandidateProfileDropdown";
import RecruiterProfileDropdown from "../components/dashboard/RecruiterProfileDropdown";
import { Card } from "../components/dashboard/DashboardWidgets";
import { Icon } from "../components/dashboard/DashboardIcons";
import {
  makeGo as recruiterGo,
  recruiterMobileNav,
  recruiterNav,
} from "../components/dashboard/recruiterChrome";
import {
  candidateMobileNav,
  candidateNav,
  makeGo as candidateGo,
} from "../components/dashboard/candidateChrome";
import {
  listNotifications,
  markAllNotificationsRead,
  markNotificationRead,
} from "../services/notificationApi";

const TYPE_STYLE = {
  application: "bg-brand/10 text-brand",
  interview: "bg-accent/15 text-accent",
  status: "bg-blue-50 text-blue-600",
  system: "bg-gray-100 text-muted",
};
const TYPE_ICON = {
  application: "applications",
  interview: "calendar",
  status: "eye",
  system: "messages",
};

function ago(iso) {
  if (!iso) return "";
  const diff = (Date.now() - new Date(iso).getTime()) / 1000;
  if (diff < 3600) return `${Math.max(1, Math.round(diff / 60))}m ago`;
  if (diff < 86400) return `${Math.round(diff / 3600)}h ago`;
  return `${Math.round(diff / 86400)}d ago`;
}

export default function NotificationsPage() {
  const { user, logout } = useAuth();
  const navigate = useNavigate();
  const isRecruiter = user?.role === "recruiter";
  const go = (isRecruiter ? recruiterGo : candidateGo)(navigate);

  const [items, setItems] = useState([]);
  const [state, setState] = useState("loading");

  const load = () =>
    listNotifications()
      .then((d) => (setItems(d), setState("ready")))
      .catch(() => setState("error"));

  useEffect(() => {
    load();
  }, []);

  const onLogout = async () => {
    await logout();
    navigate("/");
  };

  const onRowClick = async (n) => {
    if (!n.is_read) {
      await markNotificationRead(n.id);
      setItems((prev) => prev.map((x) => (x.id === n.id ? { ...x, is_read: true } : x)));
    }
  };
  const onMarkAll = async () => {
    await markAllNotificationsRead();
    setItems((prev) => prev.map((x) => ({ ...x, is_read: true })));
  };

  return (
    <DashboardLayout
      title="Notifications"
      subtitle={isRecruiter ? "Recruiter" : "Candidate"}
      searchPlaceholder="Search…"
      nav={isRecruiter ? recruiterNav("notifications") : candidateNav("notifications")}
      mobileNav={isRecruiter ? recruiterMobileNav("notifications") : candidateMobileNav("notifications")}
      sidebarCta={isRecruiter ? { label: "Post a Job", onClick: () => navigate("/jobs/new") } : undefined}
      user={{ name: user?.email?.split("@")[0] || "User", roleLabel: isRecruiter ? "Recruiter" : "Candidate" }}
      onNavigate={(item) => go(item.key)}
      onLogout={onLogout}
      profileMenu={isRecruiter ? <RecruiterProfileDropdown /> : <CandidateProfileDropdown />}
    >
      <section className="mb-6 flex items-center justify-between">
        <h1 className="text-2xl font-black text-ink sm:text-3xl">Notifications</h1>
        <button onClick={onMarkAll} className="text-sm font-semibold text-brand hover:underline">
          Mark all as read
        </button>
      </section>

      {state === "loading" && <p className="text-muted">Loading…</p>}
      {state === "error" && (
        <div className="rounded-lg border border-red-200 bg-red-50 px-4 py-3 text-sm text-red-600">
          Could not load notifications.
        </div>
      )}
      {state === "ready" && items.length === 0 && (
        <Card className="p-10 text-center text-muted">You're all caught up — no notifications.</Card>
      )}

      {items.length > 0 && (
        <Card className="divide-y divide-gray-100 overflow-hidden">
          {items.map((n) => (
            <button
              key={n.id}
              onClick={() => onRowClick(n)}
              className={`flex w-full items-start gap-3 p-4 text-left transition-colors hover:bg-surface ${
                n.is_read ? "" : "bg-brand/5"
              }`}
            >
              <span className={`mt-0.5 grid h-9 w-9 flex-shrink-0 place-items-center rounded-full ${TYPE_STYLE[n.type] || TYPE_STYLE.system}`}>
                <Icon name={TYPE_ICON[n.type] || "messages"} className="h-4 w-4" />
              </span>
              <div className="min-w-0 flex-1">
                <div className="flex items-center justify-between gap-2">
                  <span className="truncate font-bold text-ink">{n.title}</span>
                  <span className="flex-shrink-0 text-[11px] text-muted">{ago(n.created_at)}</span>
                </div>
                {n.message && <p className="text-sm text-muted">{n.message}</p>}
              </div>
              {!n.is_read && <span className="mt-2 h-2 w-2 flex-shrink-0 rounded-full bg-brand" />}
            </button>
          ))}
        </Card>
      )}
    </DashboardLayout>
  );
}
