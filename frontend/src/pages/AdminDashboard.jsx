/*
 * src/pages/AdminDashboard.jsx
 * ============================
 * MVC ROLE: VIEW (frontend) + inline CONTROLLER. Admin platform overview: live
 * stat cards + recent users + platform health. Rendered by the role dispatcher
 * for admin users (/dashboard).
 */

import { useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";

import AdminShell from "../components/admin/AdminShell";
import { Avatar, Card, StatCard } from "../components/dashboard/DashboardWidgets";
import { makeGo } from "../components/dashboard/adminChrome";
import { resolveAvatar } from "../utils/avatars";
import { getAdminStats } from "../services/adminApi";
import { listUsers } from "../services/adminUsersApi";

const STAT_META = [
  { icon: "candidates", label: "Total Users", tone: "brand", key: "total_users" },
  { icon: "person", label: "Candidates", tone: "blue", key: "candidates" },
  { icon: "briefcase", label: "Recruiters", tone: "accent", key: "recruiters" },
  { icon: "company", label: "Companies", tone: "amber", key: "companies" },
  { icon: "briefcase", label: "Jobs", tone: "brand", key: "jobs" },
  { icon: "applications", label: "Applications", tone: "blue", key: "applications" },
];

const ROLE_BADGE = {
  candidate: "bg-brand/10 text-brand",
  recruiter: "bg-blue-50 text-blue-600",
  admin: "bg-accent/15 text-accent",
};

export default function AdminDashboard() {
  const navigate = useNavigate();
  const go = makeGo(navigate);

  const [stats, setStats] = useState(null);
  const [users, setUsers] = useState([]);

  useEffect(() => {
    getAdminStats().then(setStats).catch(() => {});
    listUsers().then((u) => setUsers(u.slice(0, 6))).catch(() => {});
  }, []);

  const cards = STAT_META.map((m) => ({ icon: m.icon, label: m.label, tone: m.tone, value: stats?.[m.key] ?? 0 }));

  return (
    <AdminShell active="dashboard" title="Admin Overview">
      <section className="mb-8">
        <h1 className="text-2xl font-black text-ink sm:text-3xl">Platform overview</h1>
        <p className="mt-1 text-muted">Real-time platform stats and health.</p>
      </section>

      <section className="mb-8 grid grid-cols-2 gap-4 lg:grid-cols-3 lg:gap-6">
        {cards.map((c) => (
          <StatCard key={c.label} {...c} />
        ))}
      </section>

      <section className="grid grid-cols-1 gap-6 lg:grid-cols-12 lg:gap-8">
        <div className="lg:col-span-8">
          <Card className="overflow-hidden">
            <div className="flex items-center justify-between border-b border-gray-100 p-5">
              <h2 className="text-lg font-bold text-ink">Recent users</h2>
              <button onClick={() => go("users")} className="text-sm font-semibold text-brand hover:underline">View all</button>
            </div>
            <div className="divide-y divide-gray-100">
              {users.length === 0 && <p className="p-6 text-center text-sm text-muted">No users yet.</p>}
              {users.map((u) => (
                <div key={u.id} className="flex items-center gap-3 p-4">
                  <Avatar name={u.full_name || u.email} src={resolveAvatar({ avatarUrl: u.avatar_url, role: u.role, gender: u.gender })} size="h-9 w-9" />
                  <div className="min-w-0 flex-1">
                    <p className="truncate text-sm font-bold text-ink">{u.full_name || u.email}</p>
                    <p className="text-[11px] text-muted">{new Date(u.created_at).toLocaleDateString()}</p>
                  </div>
                  <span className={`rounded-full px-2.5 py-0.5 text-[11px] font-bold capitalize ${ROLE_BADGE[u.role] || "bg-gray-100 text-muted"}`}>{u.role}</span>
                  <span className={`rounded-full px-2 py-0.5 text-[10px] font-bold ${u.is_active ? "bg-accent/15 text-accent" : "bg-red-50 text-red-600"}`}>
                    {u.is_active ? "Active" : "Disabled"}
                  </span>
                </div>
              ))}
            </div>
          </Card>
        </div>
        <div className="lg:col-span-4">
          <Card className="p-6">
            <h2 className="mb-4 text-lg font-bold text-ink">Platform health</h2>
            <ul className="space-y-3 text-sm">
              <li className="flex justify-between"><span className="text-muted">Open jobs</span><span className="font-semibold text-ink">{stats?.open_jobs ?? 0}</span></li>
              <li className="flex justify-between"><span className="text-muted">Applications</span><span className="font-semibold text-ink">{stats?.applications ?? 0}</span></li>
              <li className="flex justify-between"><span className="text-muted">Interviews</span><span className="font-semibold text-ink">{stats?.interviews ?? 0}</span></li>
              <li className="flex justify-between"><span className="text-muted">Admins</span><span className="font-semibold text-ink">{stats?.admins ?? 0}</span></li>
            </ul>
          </Card>
        </div>
      </section>
    </AdminShell>
  );
}
