/*
 * src/pages/admin/AdminJobsPage.jsx
 * =================================
 * MVC ROLE: VIEW + inline CONTROLLER. Admin jobs control: search + status
 * filter + per-row view/disable/delete.
 */

import { useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";

import AdminShell from "../../components/admin/AdminShell";
import { Card } from "../../components/dashboard/DashboardWidgets";
import { deleteJob, listJobs, updateJob } from "../../services/adminJobsApi";

const STATUS_BADGE = {
  open: "bg-accent/15 text-accent",
  closed: "bg-gray-100 text-muted",
  draft: "bg-amber-50 text-amber-600",
  archived: "bg-gray-100 text-muted",
};
const STATUS_FILTERS = [["", "All"], ["open", "Open"], ["closed", "Closed"], ["draft", "Draft"]];

export default function AdminJobsPage() {
  const navigate = useNavigate();
  const [rows, setRows] = useState([]);
  const [status, setStatus] = useState("");
  const [q, setQ] = useState("");
  const [state, setState] = useState("loading");

  const load = () => {
    setState("loading");
    listJobs({ status: status || undefined, q: q || undefined })
      .then((d) => { setRows(d); setState("ready"); })
      .catch(() => setState("error"));
  };

  useEffect(() => {
    const t = setTimeout(load, 250);
    return () => clearTimeout(t);
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [status, q]);

  const toggle = async (j) => {
    await updateJob(j.id, { is_active: !j.is_active });
    load();
  };
  const remove = async (j) => {
    if (!window.confirm(`Delete job "${j.title}"? This removes its applications and matching records.`)) return;
    await deleteJob(j.id);
    load();
  };

  return (
    <AdminShell active="jobs" title="Jobs" search="Search jobs…">
      <section className="mb-6">
        <h1 className="text-2xl font-black text-ink sm:text-3xl">Jobs</h1>
        <p className="mt-1 text-muted">All jobs across the platform.</p>
      </section>

      <div className="mb-4 flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between">
        <div className="flex flex-wrap gap-2">
          {STATUS_FILTERS.map(([k, label]) => (
            <button key={k || "all"} onClick={() => setStatus(k)}
              className={`rounded-full px-4 py-1.5 text-sm font-semibold transition ${status === k ? "bg-brand text-white" : "bg-white text-muted hover:text-brand"}`}>
              {label}
            </button>
          ))}
        </div>
        <input value={q} onChange={(e) => setQ(e.target.value)} placeholder="Search jobs"
          className="w-full rounded-full border border-gray-200 px-4 py-2 text-sm outline-none focus:border-brand focus:ring-2 focus:ring-brand/30 sm:w-72" />
      </div>

      {state === "loading" && <p className="text-muted">Loading…</p>}
      {state === "error" && <div className="rounded-lg border border-red-200 bg-red-50 px-4 py-3 text-sm text-red-600">Could not load jobs.</div>}
      {state === "ready" && rows.length === 0 && <Card className="p-10 text-center text-muted">No jobs found.</Card>}

      {rows.length > 0 && (
        <Card className="divide-y divide-gray-100 overflow-hidden">
          {rows.map((j) => (
            <div key={j.id} className="flex flex-col gap-3 p-4 sm:flex-row sm:items-center sm:justify-between">
              <button onClick={() => navigate(`/admin/jobs/${j.id}`)} className="min-w-0 text-left">
                <p className="truncate font-bold text-ink hover:text-brand">{j.title}</p>
                <p className="truncate text-[11px] text-muted">
                  {[j.company_name, j.recruiter_name, j.location].filter(Boolean).join(" · ")}
                </p>
              </button>
              <div className="flex items-center gap-3">
                <span className="text-[11px] text-muted">{j.applicants_count} applicants</span>
                {j.avg_match != null && <span className="text-[11px] font-semibold text-brand">{Math.round(j.avg_match)}% match</span>}
                <span className={`rounded-full px-2.5 py-0.5 text-[11px] font-bold capitalize ${STATUS_BADGE[j.status] || "bg-gray-100 text-muted"}`}>{j.status}</span>
                {!j.is_active && <span className="rounded-full bg-red-50 px-2 py-0.5 text-[10px] font-bold text-red-600">Disabled</span>}
                <button onClick={() => navigate(`/admin/jobs/${j.id}`)} className="rounded-lg border border-gray-200 px-2.5 py-1 text-xs font-semibold text-ink hover:bg-surface">View</button>
                <button onClick={() => toggle(j)} className="rounded-lg border border-gray-200 px-2.5 py-1 text-xs font-semibold text-muted hover:bg-surface">{j.is_active ? "Disable" : "Enable"}</button>
                <button onClick={() => remove(j)} className="rounded-lg border border-red-200 px-2.5 py-1 text-xs font-semibold text-red-600 hover:bg-red-50">Delete</button>
              </div>
            </div>
          ))}
        </Card>
      )}
    </AdminShell>
  );
}
