/*
 * src/pages/admin/AdminUsersSettingsPage.jsx
 * ==========================================
 * MVC ROLE: VIEW + inline CONTROLLER. Settings → Admin Users: list/create/edit/
 * enable-disable/delete admin accounts. The current admin's own row is locked
 * (cannot disable/delete; password changed from Security).
 */

import { useEffect, useState } from "react";

import AdminSettingsLayout from "../../components/admin/AdminSettingsLayout";
import { Avatar, Card } from "../../components/dashboard/DashboardWidgets";
import { fallbackAvatar } from "../../utils/avatars";
import {
  createAdmin, deleteAdmin, listAdmins, setAdminStatus,
} from "../../services/adminUsersApi";

export default function AdminUsersSettingsPage() {
  const [rows, setRows] = useState([]);
  const [state, setState] = useState("loading");
  const [adding, setAdding] = useState(false);
  const [email, setEmail] = useState("");
  const [name, setName] = useState("");
  const [pw, setPw] = useState("");
  const [err, setErr] = useState("");

  const load = () => {
    setState("loading");
    listAdmins().then((d) => { setRows(d); setState("ready"); }).catch(() => setState("error"));
  };
  // eslint-disable-next-line react-hooks/set-state-in-effect
  useEffect(() => { load(); }, []);

  const create = async () => {
    setErr("");
    if (pw.length < 8) return setErr("Password must be at least 8 characters.");
    try {
      await createAdmin({ email, full_name: name, password: pw });
      setEmail(""); setName(""); setPw(""); setAdding(false);
      load();
    } catch (e) {
      setErr(e?.response?.data?.detail || "Could not create admin.");
    }
  };

  const toggle = async (a) => {
    try { await setAdminStatus(a.id, !a.is_active); load(); }
    catch (e) { alert(e?.response?.data?.detail || "Action not allowed."); }
  };
  const remove = async (a) => {
    if (!window.confirm(`Delete admin ${a.email}?`)) return;
    try { await deleteAdmin(a.id); load(); }
    catch (e) { alert(e?.response?.data?.detail || "Action not allowed."); }
  };

  return (
    <AdminSettingsLayout active="admin-users" title="Admin Users">
      <div className="mb-6 flex items-center justify-between">
        <h1 className="text-2xl font-black text-ink">Admin Users</h1>
        <button onClick={() => setAdding((a) => !a)} className="rounded-lg bg-brand px-4 py-2 text-sm font-bold text-white hover:bg-brand-dark">
          {adding ? "Close" : "Add admin"}
        </button>
      </div>

      {adding && (
        <Card className="mb-6 p-5">
          {err && <div className="mb-3 rounded-lg border border-red-200 bg-red-50 px-3 py-2 text-sm text-red-600">{err}</div>}
          <div className="grid grid-cols-1 gap-3 sm:grid-cols-3">
            <input value={name} onChange={(e) => setName(e.target.value)} placeholder="Full name" className="rounded-lg border border-gray-200 px-3 py-2 text-sm outline-none focus:border-brand" />
            <input value={email} onChange={(e) => setEmail(e.target.value)} placeholder="Email" className="rounded-lg border border-gray-200 px-3 py-2 text-sm outline-none focus:border-brand" />
            <input type="password" value={pw} onChange={(e) => setPw(e.target.value)} placeholder="Password (min 8)" className="rounded-lg border border-gray-200 px-3 py-2 text-sm outline-none focus:border-brand" />
          </div>
          <button onClick={create} className="mt-3 rounded-lg bg-brand px-4 py-2 text-sm font-bold text-white hover:bg-brand-dark">Create admin</button>
        </Card>
      )}

      <p className="mb-3 text-xs text-muted">You can't disable or delete your own account, and your password is changed from Security.</p>

      {state === "loading" && <p className="text-muted">Loading…</p>}
      {state === "error" && <div className="rounded-lg border border-red-200 bg-red-50 px-4 py-3 text-sm text-red-600">Could not load admins.</div>}

      {state === "ready" && (
        <Card className="divide-y divide-gray-100 overflow-hidden">
          {rows.map((a) => (
            <div key={a.id} className="flex items-center justify-between gap-3 p-4">
              <div className="flex items-center gap-3">
                <Avatar name={a.full_name || a.email} src={fallbackAvatar("admin")} size="h-10 w-10" />
                <div className="min-w-0">
                  <p className="truncate text-sm font-bold text-ink">
                    {a.full_name || "—"} {a.is_self && <span className="ml-1 rounded-full bg-brand/10 px-2 py-0.5 text-[10px] font-bold text-brand">You</span>}
                  </p>
                  <p className="truncate text-xs text-muted">{a.email}</p>
                </div>
              </div>
              <div className="flex items-center gap-3">
                <span className={`rounded-full px-2 py-0.5 text-[10px] font-bold ${a.is_active ? "bg-accent/15 text-accent" : "bg-red-50 text-red-600"}`}>{a.is_active ? "Active" : "Disabled"}</span>
                <button onClick={() => toggle(a)} disabled={a.is_self}
                  className={`rounded-lg border px-2.5 py-1 text-xs font-semibold ${a.is_self ? "cursor-not-allowed border-gray-100 text-gray-300" : "border-gray-200 text-muted hover:bg-surface"}`}>
                  {a.is_active ? "Disable" : "Enable"}
                </button>
                <button onClick={() => remove(a)} disabled={a.is_self}
                  className={`rounded-lg border px-2.5 py-1 text-xs font-semibold ${a.is_self ? "cursor-not-allowed border-gray-100 text-gray-300" : "border-red-200 text-red-600 hover:bg-red-50"}`}>
                  Delete
                </button>
              </div>
            </div>
          ))}
        </Card>
      )}
    </AdminSettingsLayout>
  );
}
