/*
 * src/pages/RecruiterApplications.jsx
 * ===================================
 * MVC ROLE: VIEW (frontend) + inline CONTROLLER. Recruiter applicants view for
 * one job: lists applicants with a status dropdown to advance them. Loads from
 * applicationApi; status change is Controller logic. Route /jobs/:id/applicants.
 * Matches the approved Stitch "Applicants" design.
 */

import { useEffect, useState } from "react";
import { useNavigate, useParams } from "react-router-dom";

import { useAuth } from "../context/AuthContext";
import DashboardLayout from "../components/dashboard/DashboardLayout";
import RecruiterProfileDropdown from "../components/dashboard/RecruiterProfileDropdown";
import { Avatar, Card } from "../components/dashboard/DashboardWidgets";
import {
  makeGo,
  recruiterMobileNav,
  recruiterNav,
} from "../components/dashboard/recruiterChrome";
import { getJob } from "../services/jobApi";
import {
  listApplicantsForJob,
  updateApplicationStatus,
} from "../services/applicationApi";
import { APP_STATUSES, APP_STATUS_BADGE } from "../utils/applicationFormat";

const FILTERS = ["all", ...APP_STATUSES];

export default function RecruiterApplications() {
  const { id } = useParams();
  const { user } = useAuth();
  const navigate = useNavigate();
  const go = makeGo(navigate);

  const [job, setJob] = useState(null);
  const [apps, setApps] = useState([]);
  const [filter, setFilter] = useState("all");
  const [state, setState] = useState("loading");

  const load = () =>
    Promise.all([getJob(id), listApplicantsForJob(id)])
      .then(([j, a]) => (setJob(j), setApps(a), setState("ready")))
      .catch(() => setState("error"));

  useEffect(() => {
    load();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [id]);

  const changeStatus = async (appId, status) => {
    const updated = await updateApplicationStatus(appId, status);
    setApps((prev) => prev.map((a) => (a.id === appId ? { ...a, status: updated.status } : a)));
  };

  const shown = filter === "all" ? apps : apps.filter((a) => a.status === filter);

  return (
    <DashboardLayout
      title="Applicants"
      subtitle="Recruiter"
      searchPlaceholder="Search applicants…"
      nav={recruiterNav("applications")}
      mobileNav={recruiterMobileNav("applications")}
      sidebarCta={{ label: "Post a Job", onClick: () => navigate("/jobs/new") }}
      user={{ name: user?.email?.split("@")[0] || "Recruiter", roleLabel: "Recruiter" }}
      onNavigate={(item) => go(item.key)}
      profileMenu={<RecruiterProfileDropdown />}
    >
      <button onClick={() => navigate(`/jobs/${id}`)} className="mb-4 text-sm font-semibold text-brand hover:underline">
        ← Back to job
      </button>

      {state === "loading" && <p className="text-muted">Loading…</p>}
      {state === "error" && (
        <div className="rounded-lg border border-red-200 bg-red-50 px-4 py-3 text-sm text-red-600">
          Could not load applicants (is this your job?).
        </div>
      )}

      {state === "ready" && (
        <>
          <section className="mb-6">
            <div className="flex flex-wrap items-center gap-3">
              <h1 className="text-2xl font-black text-ink sm:text-3xl">
                Applicants{job ? ` for ${job.title}` : ""}
              </h1>
              <span className="rounded-full bg-brand/10 px-3 py-1 text-sm font-bold text-brand">
                {apps.length} applicant{apps.length === 1 ? "" : "s"}
              </span>
            </div>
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

          {shown.length === 0 ? (
            <Card className="p-10 text-center text-muted">No applicants in this view.</Card>
          ) : (
            <Card className="divide-y divide-gray-100">
              {shown.map((a) => (
                <div key={a.id} className="flex flex-col gap-3 p-4 sm:flex-row sm:items-center sm:justify-between">
                  <div className="flex items-center gap-3">
                    <Avatar name={a.candidate_email || "?"} size="h-10 w-10" />
                    <div className="min-w-0">
                      <p className="truncate font-bold text-ink">{a.candidate_email || `Candidate #${a.candidate_id}`}</p>
                      {a.cover_letter && <p className="truncate text-xs text-muted">{a.cover_letter}</p>}
                    </div>
                  </div>
                  <div className="flex items-center gap-3">
                    <span className={`rounded-full px-2.5 py-0.5 text-[11px] font-bold capitalize ${APP_STATUS_BADGE[a.status]}`}>
                      {a.status}
                    </span>
                    <button
                      onClick={() => navigate(`/applications/${a.id}/schedule-interview`)}
                      className="rounded-lg border border-brand px-3 py-1.5 text-sm font-semibold text-brand hover:bg-brand/5"
                    >
                      Schedule
                    </button>
                    <select
                      value={a.status}
                      onChange={(e) => changeStatus(a.id, e.target.value)}
                      className="rounded-lg border border-gray-300 bg-white px-2 py-1.5 text-sm capitalize outline-none focus:border-brand focus:ring-1 focus:ring-brand"
                    >
                      {APP_STATUSES.map((s) => (
                        <option key={s} value={s}>{s}</option>
                      ))}
                    </select>
                  </div>
                </div>
              ))}
            </Card>
          )}
        </>
      )}
    </DashboardLayout>
  );
}
