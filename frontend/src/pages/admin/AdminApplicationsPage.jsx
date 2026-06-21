/*
 * src/pages/admin/AdminApplicationsPage.jsx
 * =========================================
 * MVC ROLE: VIEW + inline CONTROLLER. Platform-wide applications list (search +
 * status), each linking to its job.
 */

import { useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";

import AdminShell from "../../components/admin/AdminShell";
import { Card } from "../../components/dashboard/DashboardWidgets";
import { listApplications } from "../../services/adminMatchingApi";

const STATUS = [["", "All"], ["applied", "Applied"], ["shortlisted", "Shortlisted"], ["rejected", "Rejected"], ["accepted", "Accepted"]];
const BADGE = {
  applied: "bg-blue-50 text-blue-600",
  reviewing: "bg-amber-50 text-amber-600",
  shortlisted: "bg-brand/10 text-brand",
  rejected: "bg-red-50 text-red-600",
  accepted: "bg-accent/15 text-accent",
};

export default function AdminApplicationsPage() {
  const navigate = useNavigate();
  const [rows, setRows] = useState([]);
  const [status, setStatus] = useState("");
  const [q, setQ] = useState("");
  const [state, setState] = useState("loading");

  const load = () => {
    setState("loading");
    listApplications({ status: status || undefined, q: q || undefined })
      .then((d) => { setRows(d); setState("ready"); })
      .catch(() => setState("error"));
  };

  useEffect(() => {
    const t = setTimeout(load, 250);
    return () => clearTimeout(t);
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [status, q]);

  return (
    <AdminShell active="applications" title="Applications" search="Search applications…">
      <section className="mb-6">
        <h1 className="text-2xl font-black text-ink sm:text-3xl">Applications</h1>
        <p className="mt-1 text-muted">All applications across the platform.</p>
      </section>

      <div className="mb-4 flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between">
        <div className="flex flex-wrap gap-2">
          {STATUS.map(([k, label]) => (
            <button key={k || "all"} onClick={() => setStatus(k)}
              className={`rounded-full px-4 py-1.5 text-sm font-semibold transition ${status === k ? "bg-brand text-white" : "bg-white text-muted hover:text-brand"}`}>
              {label}
            </button>
          ))}
        </div>
        <input value={q} onChange={(e) => setQ(e.target.value)} placeholder="Search by name, email, job"
          className="w-full rounded-full border border-gray-200 px-4 py-2 text-sm outline-none focus:border-brand focus:ring-2 focus:ring-brand/30 sm:w-72" />
      </div>

      {state === "loading" && <p className="text-muted">Loading…</p>}
      {state === "error" && <div className="rounded-lg border border-red-200 bg-red-50 px-4 py-3 text-sm text-red-600">Could not load applications.</div>}
      {state === "ready" && rows.length === 0 && <Card className="p-10 text-center text-muted">No applications found.</Card>}

      {rows.length > 0 && (
        <Card className="divide-y divide-gray-100 overflow-hidden">
          {rows.map((a) => (
            <div key={a.id} className="flex items-center justify-between gap-3 p-4">
              <div className="min-w-0">
                <p className="truncate text-sm font-bold text-ink">{a.name || "—"}</p>
                <p className="truncate text-[11px] text-muted">{a.email}</p>
              </div>
              <button onClick={() => a.job_id && navigate(`/admin/jobs/${a.job_id}`)} className="min-w-0 flex-1 px-3 text-left">
                <p className="truncate text-sm text-ink hover:text-brand">{a.job_title || "—"}</p>
                <p className="truncate text-[11px] text-muted">{a.company_name}</p>
              </button>
              <span className={`rounded-full px-2.5 py-0.5 text-[11px] font-bold capitalize ${BADGE[a.status] || "bg-gray-100 text-muted"}`}>{a.status}</span>
            </div>
          ))}
        </Card>
      )}
    </AdminShell>
  );
}
