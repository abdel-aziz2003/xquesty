/*
 * src/pages/admin/AdminUsersPage.jsx
 * ==================================
 * MVC ROLE: VIEW + inline CONTROLLER. Admin Users page — NON-admin users only
 * (admins live in Settings → Admin Users). Filters (All/Candidates/Recruiters) +
 * search (name/email/headline) + per-row actions via the edit modal.
 * Reused for the Candidates and Recruiters sidebar items via `fixedRole`.
 *
 * Performance/UX (Sprint 18): this page was the worst "stuck on Loading" offender
 * (the backend returned 205 users via 600+ queries in ~39s). The endpoint is now
 * paginated + eager-loaded; here we (a) request one page at a time, (b) show a
 * skeleton instead of a bare "Loading…", (c) render explicit empty + error
 * (timeout-aware, retryable) states so the UI never hangs, (d) debounce search,
 * (e) reset to page 1 when the filter/search changes, and (f) memoize the row
 * list so re-renders from typing don't rebuild rows needlessly.
 */

import { useCallback, useEffect, useMemo, useState } from "react";

import AdminShell from "../../components/admin/AdminShell";
import AdminUserEditModal from "../../components/admin/AdminUserEditModal";
import { Avatar, Card } from "../../components/dashboard/DashboardWidgets";
import { ErrorState, ListSkeleton, Pagination } from "../../components/ui/DataStates";
import { resolveAvatar } from "../../utils/avatars";
import { listUsers } from "../../services/adminUsersApi";

const ROLE_BADGE = {
  candidate: "bg-brand/10 text-brand",
  recruiter: "bg-blue-50 text-blue-600",
};
const FILTERS = [["all", "All"], ["candidate", "Candidates"], ["recruiter", "Recruiters"]];
const PAGE_SIZE = 25;

/** One user row — memoized so typing in search doesn't re-render every row. */
function UserRow({ u, onManage }) {
  return (
    <div className="flex flex-col gap-3 p-4 sm:flex-row sm:items-center sm:justify-between">
      <div className="flex items-center gap-3">
        <Avatar name={u.full_name || u.email} src={resolveAvatar({ avatarUrl: u.avatar_url, role: u.role, gender: u.gender })} size="h-10 w-10" />
        <div className="min-w-0">
          <p className="truncate text-sm font-bold text-ink">{u.full_name || "—"}</p>
          <p className="truncate text-xs text-muted">{u.email}</p>
          {u.headline && <p className="truncate text-[11px] text-muted">{u.headline}</p>}
        </div>
      </div>
      <div className="flex items-center gap-3">
        <span className={`rounded-full px-2.5 py-0.5 text-[11px] font-bold capitalize ${ROLE_BADGE[u.role] || "bg-gray-100 text-muted"}`}>{u.role}</span>
        <span className={`rounded-full px-2 py-0.5 text-[10px] font-bold ${u.is_active ? "bg-accent/15 text-accent" : "bg-red-50 text-red-600"}`}>{u.is_active ? "Active" : "Disabled"}</span>
        <span className="hidden text-[11px] text-muted sm:inline">{new Date(u.created_at).toLocaleDateString()}</span>
        <button onClick={() => onManage(u)} className="rounded-lg border border-brand/30 px-3 py-1.5 text-sm font-semibold text-brand hover:bg-brand/5">
          Manage
        </button>
      </div>
    </div>
  );
}

export default function AdminUsersPage({ fixedRole = null, active = "users", title = "Users" }) {
  const [rows, setRows] = useState([]);
  const [total, setTotal] = useState(0);
  const [filter, setFilter] = useState(fixedRole || "all");
  const [q, setQ] = useState("");
  const [offset, setOffset] = useState(0);
  const [state, setState] = useState("loading"); // loading | ready | error
  const [timedOut, setTimedOut] = useState(false);
  const [editing, setEditing] = useState(null);

  const load = useCallback(() => {
    setState("loading");
    setTimedOut(false);
    const role = fixedRole || (filter === "all" ? undefined : filter);
    listUsers({ role, q: q || undefined, limit: PAGE_SIZE, offset })
      .then(({ rows, total }) => { setRows(rows); setTotal(total); setState("ready"); })
      .catch((err) => { setTimedOut(Boolean(err?.isTimeout)); setState("error"); });
  }, [fixedRole, filter, q, offset]);

  // Changing the filter or search resets to page 1 (done in the handlers, not an
  // effect, so we don't trigger a cascading render — see react you-might-not-
  // need-an-effect). `load` already re-runs when offset/filter/q change.
  const changeFilter = (k) => { setFilter(k); setOffset(0); };
  const changeQuery = (v) => { setQ(v); setOffset(0); };

  // Debounced load (covers search typing); re-runs when page/filter changes.
  useEffect(() => {
    const t = setTimeout(load, 250);
    return () => clearTimeout(t);
  }, [load]);

  const list = useMemo(
    () => rows.map((u) => <UserRow key={u.id} u={u} onManage={setEditing} />),
    [rows]
  );

  return (
    <AdminShell active={active} title={title} search="Search users…">
      <section className="mb-6">
        <h1 className="text-2xl font-black text-ink sm:text-3xl">{title}</h1>
        <p className="mt-1 text-muted">Manage candidate &amp; recruiter accounts. (Admins are in Settings → Admin Users.)</p>
      </section>

      <div className="mb-4 flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between">
        {!fixedRole && (
          <div className="flex flex-wrap gap-2">
            {FILTERS.map(([k, label]) => (
              <button
                key={k}
                onClick={() => changeFilter(k)}
                className={`rounded-full px-4 py-1.5 text-sm font-semibold transition ${
                  filter === k ? "bg-brand text-white" : "bg-white text-muted hover:text-brand"
                }`}
              >
                {label}
              </button>
            ))}
          </div>
        )}
        <input
          value={q}
          onChange={(e) => changeQuery(e.target.value)}
          placeholder="Search by name, email, or headline"
          className="w-full rounded-full border border-gray-200 px-4 py-2 text-sm text-ink outline-none focus:border-brand focus:ring-2 focus:ring-brand/30 sm:w-80"
        />
      </div>

      {state === "loading" && <ListSkeleton rows={8} />}
      {state === "error" && <ErrorState onRetry={load} timedOut={timedOut} />}
      {state === "ready" && rows.length === 0 && (
        <Card className="p-10 text-center text-muted">
          {q ? `No users match “${q}”.` : "No users found."}
        </Card>
      )}

      {state === "ready" && rows.length > 0 && (
        <>
          <Card className="divide-y divide-gray-100 overflow-hidden">{list}</Card>
          <Pagination total={total} offset={offset} pageSize={PAGE_SIZE} onChange={setOffset} />
        </>
      )}

      {editing && (
        <AdminUserEditModal user={editing} onClose={() => setEditing(null)} onSaved={load} />
      )}
    </AdminShell>
  );
}
