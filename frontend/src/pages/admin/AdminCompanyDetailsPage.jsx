/*
 * src/pages/admin/AdminCompanyDetailsPage.jsx
 * ===========================================
 * MVC ROLE: VIEW + inline CONTROLLER. Admin company detail: profile + owner +
 * the company's jobs, applications across its jobs, and matching results.
 */

import { useEffect, useState } from "react";
import { useNavigate, useParams } from "react-router-dom";

import AdminShell from "../../components/admin/AdminShell";
import { Card } from "../../components/dashboard/DashboardWidgets";
import { Icon } from "../../components/dashboard/DashboardIcons";
import { scoreColor } from "../../utils/score";
import {
  companyApplications, companyJobs, companyMatching, deleteCompany, getCompany,
} from "../../services/adminCompaniesApi";

export default function AdminCompanyDetailsPage() {
  const { id } = useParams();
  const navigate = useNavigate();
  const [c, setC] = useState(null);
  const [jobs, setJobs] = useState([]);
  const [apps, setApps] = useState([]);
  const [matching, setMatching] = useState([]);
  const [state, setState] = useState("loading");

  useEffect(() => {
    Promise.all([getCompany(id), companyJobs(id), companyApplications(id), companyMatching(id)])
      .then(([cc, j, a, m]) => { setC(cc); setJobs(j); setApps(a); setMatching(m); setState("ready"); })
      .catch(() => setState("error"));
  }, [id]);

  const remove = async () => {
    if (!window.confirm(`Delete "${c.company_name}"?`)) return;
    await deleteCompany(id);
    navigate("/admin/companies");
  };

  if (state === "loading") return <AdminShell active="companies" title="Company"><p className="text-muted">Loading…</p></AdminShell>;
  if (state === "error" || !c) return <AdminShell active="companies" title="Company"><div className="rounded-lg border border-red-200 bg-red-50 px-4 py-3 text-sm text-red-600">Company not found.</div></AdminShell>;

  return (
    <AdminShell active="companies" title="Company details">
      <button onClick={() => navigate("/admin/companies")} className="mb-4 text-sm font-semibold text-brand hover:underline">← Companies</button>

      <Card className="mb-6 p-6">
        <div className="flex flex-col gap-4 sm:flex-row sm:items-start sm:justify-between">
          <div className="flex items-center gap-4">
            <span className="grid h-14 w-14 place-items-center rounded-2xl bg-brand/10 text-brand"><Icon name="company" className="h-7 w-7" /></span>
            <div>
              <h1 className="text-2xl font-black text-ink">{c.company_name}</h1>
              <p className="mt-1 text-sm text-muted">{[c.industry, c.location, c.website].filter(Boolean).join(" · ") || "—"}</p>
              <p className="mt-1 text-[11px] text-muted">Owner: {c.owner_name || "—"} ({c.owner_email || "—"})</p>
            </div>
          </div>
          <button onClick={remove} className="self-start rounded-lg border border-red-200 px-3 py-1.5 text-sm font-semibold text-red-600 hover:bg-red-50">Delete</button>
        </div>
        <div className="mt-4 flex gap-2">
          <span className="rounded-full bg-surface px-3 py-1 text-xs font-semibold text-ink">{c.jobs_count} jobs</span>
          <span className="rounded-full bg-surface px-3 py-1 text-xs font-semibold text-ink">{c.applicants_count} applicants</span>
        </div>
      </Card>

      <Card className="mb-6 overflow-hidden">
        <div className="border-b border-gray-100 p-5"><h2 className="text-lg font-bold text-ink">Jobs ({jobs.length})</h2></div>
        {jobs.length === 0 ? <p className="p-6 text-center text-sm text-muted">No jobs.</p> : (
          <div className="divide-y divide-gray-100">
            {jobs.map((j) => (
              <button key={j.id} onClick={() => navigate(`/admin/jobs/${j.id}`)} className="flex w-full items-center justify-between p-4 text-left hover:bg-surface">
                <span className="truncate font-semibold text-ink">{j.title}</span>
                <span className="flex items-center gap-3 text-[11px] text-muted">
                  <span>{j.applicants_count} applicants</span>
                  <span className="rounded-full bg-brand/10 px-2 py-0.5 font-bold capitalize text-brand">{j.status}</span>
                </span>
              </button>
            ))}
          </div>
        )}
      </Card>

      <Card className="mb-6 overflow-hidden">
        <div className="border-b border-gray-100 p-5"><h2 className="text-lg font-bold text-ink">Applications ({apps.length})</h2></div>
        {apps.length === 0 ? <p className="p-6 text-center text-sm text-muted">No applications.</p> : (
          <div className="divide-y divide-gray-100">
            {apps.map((a) => (
              <div key={a.application_id} className="flex items-center justify-between p-4">
                <div className="min-w-0">
                  <p className="truncate text-sm font-bold text-ink">{a.candidate_name || "—"}</p>
                  <p className="truncate text-[11px] text-muted">{a.job_title}</p>
                </div>
                <span className="rounded-full bg-surface px-2.5 py-0.5 text-[11px] font-bold capitalize text-ink">{a.status}</span>
              </div>
            ))}
          </div>
        )}
      </Card>

      <Card className="overflow-hidden">
        <div className="border-b border-gray-100 p-5"><h2 className="text-lg font-bold text-ink">Matching results ({matching.length})</h2></div>
        {matching.length === 0 ? <p className="p-6 text-center text-sm text-muted">No matching records.</p> : (
          <div className="divide-y divide-gray-100">
            {matching.map((m, i) => (
              <div key={i} className="flex items-center justify-between p-4">
                <div className="min-w-0">
                  <p className="truncate text-sm font-bold text-ink">{m.candidate_name || `Candidate #${m.candidate_id}`}</p>
                  <p className="truncate text-[11px] text-muted">{m.job_title}</p>
                </div>
                <span className={`text-sm font-black ${scoreColor(m.score)}`}>{Math.round(m.score)}%</span>
              </div>
            ))}
          </div>
        )}
      </Card>
    </AdminShell>
  );
}
