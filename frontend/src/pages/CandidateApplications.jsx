/*
 * src/pages/CandidateApplications.jsx
 * ===================================
 * MVC ROLE: VIEW (frontend) + inline CONTROLLER. The candidate's "My
 * Applications" page in the candidate shell. Loads applications (with nested job)
 * from applicationApi; status filter + withdraw are Controller logic. Matches the
 * approved Stitch "My Applications" design.
 */

import { useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";

import { useAuth } from "../context/AuthContext";
import DashboardLayout from "../components/dashboard/DashboardLayout";
import CandidateProfileDropdown from "../components/dashboard/CandidateProfileDropdown";
import { Card } from "../components/dashboard/DashboardWidgets";
import {
  candidateMobileNav,
  candidateNav,
  makeGo,
} from "../components/dashboard/candidateChrome";
import { listMyApplications, withdrawApplication } from "../services/applicationApi";
import { APP_STATUS_BADGE } from "../utils/applicationFormat";

const FILTERS = ["all", "applied", "reviewing", "shortlisted", "rejected"];

export default function CandidateApplications() {
  const { user, logout } = useAuth();
  const navigate = useNavigate();
  const go = makeGo(navigate);

  const [apps, setApps] = useState([]);
  const [filter, setFilter] = useState("all");
  const [state, setState] = useState("loading");

  const load = () =>
    listMyApplications()
      .then((d) => (setApps(d), setState("ready")))
      .catch(() => setState("error"));

  useEffect(() => {
    load();
  }, []);

  const onLogout = async () => {
    await logout();
    navigate("/");
  };

  const onWithdraw = async (id) => {
    if (!window.confirm("Withdraw this application?")) return;
    await withdrawApplication(id);
    load();
  };

  const shown = filter === "all" ? apps : apps.filter((a) => a.status === filter);

  return (
    <DashboardLayout
      title="My Applications"
      subtitle="Candidate"
      searchPlaceholder="Search applications…"
      nav={candidateNav("applications")}
      mobileNav={candidateMobileNav("applications")}
      user={{ name: user?.email?.split("@")[0] || "Candidate", roleLabel: "Candidate" }}
      onNavigate={(item) => go(item.key)}
      onLogout={onLogout}
      profileMenu={<CandidateProfileDropdown />}
    >
      <section className="mb-6">
        <h1 className="text-2xl font-black text-ink sm:text-3xl">My Applications</h1>
        <p className="mt-1 text-muted">Track the status of every role you applied to.</p>
      </section>

      <div className="mb-6 flex flex-wrap gap-2">
        {FILTERS.map((f) => (
          <button
            key={f}
            onClick={() => setFilter(f)}
            className={`rounded-full px-4 py-1.5 text-sm font-semibold capitalize transition ${
              filter === f ? "bg-brand text-white" : "bg-white text-muted hover:text-brand"
            }`}
          >
            {f}
          </button>
        ))}
      </div>

      {state === "loading" && <p className="text-muted">Loading…</p>}
      {state === "error" && (
        <div className="rounded-lg border border-red-200 bg-red-50 px-4 py-3 text-sm text-red-600">
          Could not load your applications.
        </div>
      )}
      {state === "ready" && shown.length === 0 && (
        <Card className="p-10 text-center text-muted">No applications here yet.</Card>
      )}

      <div className="space-y-4">
        {shown.map((a) => (
          <Card key={a.id} className="flex flex-col gap-3 p-5 sm:flex-row sm:items-center sm:justify-between">
            <div className="min-w-0">
              <div className="flex items-center gap-3">
                <h3 className="truncate text-lg font-bold text-ink">{a.job?.title || "Job"}</h3>
                <span className={`rounded-full px-2.5 py-0.5 text-[11px] font-bold capitalize ${APP_STATUS_BADGE[a.status]}`}>
                  {a.status}
                </span>
              </div>
              <p className="mt-1 text-sm text-muted">
                {[a.job?.location, a.job?.employment_type].filter(Boolean).join(" · ") || "—"}
              </p>
            </div>
            <div className="flex flex-shrink-0 gap-2">
              {a.job && (
                <button onClick={() => navigate(`/jobs/${a.job.id}`)} className="rounded-lg border border-gray-200 px-4 py-2 text-sm font-semibold text-ink hover:bg-surface">
                  View job
                </button>
              )}
              <button onClick={() => onWithdraw(a.id)} className="rounded-lg border border-red-200 px-4 py-2 text-sm font-semibold text-red-600 hover:bg-red-50">
                Withdraw
              </button>
            </div>
          </Card>
        ))}
      </div>
    </DashboardLayout>
  );
}
