/*
 * src/pages/admin/AdminCompaniesPage.jsx
 * ======================================
 * MVC ROLE: VIEW + inline CONTROLLER. Admin companies control: search + view/
 * delete; counts of jobs and applicants per company.
 */

import { useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";

import AdminShell from "../../components/admin/AdminShell";
import { Card } from "../../components/dashboard/DashboardWidgets";
import { Icon } from "../../components/dashboard/DashboardIcons";
import { deleteCompany, listCompanies } from "../../services/adminCompaniesApi";

export default function AdminCompaniesPage() {
  const navigate = useNavigate();
  const [rows, setRows] = useState([]);
  const [q, setQ] = useState("");
  const [state, setState] = useState("loading");

  const load = () => {
    setState("loading");
    listCompanies({ q: q || undefined })
      .then((d) => { setRows(d); setState("ready"); })
      .catch(() => setState("error"));
  };

  useEffect(() => {
    const t = setTimeout(load, 250);
    return () => clearTimeout(t);
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [q]);

  const remove = async (c) => {
    if (!window.confirm(`Delete "${c.company_name}"? This removes its jobs, applications and matching records.`)) return;
    await deleteCompany(c.id);
    load();
  };

  return (
    <AdminShell active="companies" title="Companies" search="Search companies…">
      <section className="mb-6">
        <h1 className="text-2xl font-black text-ink sm:text-3xl">Companies</h1>
        <p className="mt-1 text-muted">All companies on the platform.</p>
      </section>

      <div className="mb-4">
        <input value={q} onChange={(e) => setQ(e.target.value)} placeholder="Search companies"
          className="w-full rounded-full border border-gray-200 px-4 py-2 text-sm outline-none focus:border-brand focus:ring-2 focus:ring-brand/30 sm:w-80" />
      </div>

      {state === "loading" && <p className="text-muted">Loading…</p>}
      {state === "error" && <div className="rounded-lg border border-red-200 bg-red-50 px-4 py-3 text-sm text-red-600">Could not load companies.</div>}
      {state === "ready" && rows.length === 0 && <Card className="p-10 text-center text-muted">No companies found.</Card>}

      {rows.length > 0 && (
        <Card className="divide-y divide-gray-100 overflow-hidden">
          {rows.map((c) => (
            <div key={c.id} className="flex items-center gap-3 p-4">
              <span className="grid h-10 w-10 flex-shrink-0 place-items-center rounded-xl bg-brand/10 text-brand">
                <Icon name="company" className="h-5 w-5" />
              </span>
              <button onClick={() => navigate(`/admin/companies/${c.id}`)} className="min-w-0 flex-1 text-left">
                <p className="truncate font-bold text-ink hover:text-brand">{c.company_name}</p>
                <p className="truncate text-[11px] text-muted">{[c.industry, c.location, c.owner_name].filter(Boolean).join(" · ") || "—"}</p>
              </button>
              <span className="hidden text-[11px] text-muted sm:inline">{c.jobs_count} jobs · {c.applicants_count} applicants</span>
              <button onClick={() => navigate(`/admin/companies/${c.id}`)} className="rounded-lg border border-gray-200 px-2.5 py-1 text-xs font-semibold text-ink hover:bg-surface">View</button>
              <button onClick={() => remove(c)} className="rounded-lg border border-red-200 px-2.5 py-1 text-xs font-semibold text-red-600 hover:bg-red-50">Delete</button>
            </div>
          ))}
        </Card>
      )}
    </AdminShell>
  );
}
