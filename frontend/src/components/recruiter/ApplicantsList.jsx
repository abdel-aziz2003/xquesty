/*
 * src/components/recruiter/ApplicantsList.jsx
 * ===========================================
 * MVC ROLE: VIEW + inline CONTROLLER (frontend). The applicants panel for a job
 * the recruiter owns. Loads the enriched applicants (GET /jobs/{id}/applications:
 * candidate summary + live matching score), supports status filtering and sort
 * (match score / most recent), and lets the recruiter advance each application's
 * status. Each row is an ApplicantMatchCard. Reused by the job-details page and
 * the dedicated applicants page.
 */

import { useEffect, useMemo, useState } from "react";

import { listJobApplicants } from "../../services/jobApi";
import { updateApplicationStatus } from "../../services/applicationApi";
import { APP_STATUSES } from "../../utils/applicationFormat";
import { Card } from "../dashboard/DashboardWidgets";
import ApplicantMatchCard from "./ApplicantMatchCard";

const FILTERS = ["all", ...APP_STATUSES];
const SORTS = [
  { key: "match", label: "Best match" },
  { key: "recent", label: "Most recent" },
];

export default function ApplicantsList({ jobId }) {
  const [apps, setApps] = useState([]);
  const [state, setState] = useState("loading"); // loading | ready | error
  const [filter, setFilter] = useState("all");
  const [sort, setSort] = useState("match");

  useEffect(() => {
    let active = true;
    listJobApplicants(jobId)
      .then((d) => active && (setApps(d), setState("ready")))
      .catch(() => active && setState("error"));
    return () => {
      active = false;
    };
  }, [jobId]);

  const changeStatus = async (appId, status) => {
    await updateApplicationStatus(appId, status);
    setApps((prev) =>
      prev.map((a) => (a.application_id === appId ? { ...a, status } : a))
    );
  };

  const shown = useMemo(() => {
    let list = filter === "all" ? apps : apps.filter((a) => a.status === filter);
    list = [...list];
    if (sort === "match") {
      list.sort((x, y) => (y.match_score ?? -1) - (x.match_score ?? -1));
    } else {
      list.sort((x, y) => new Date(y.applied_at) - new Date(x.applied_at));
    }
    return list;
  }, [apps, filter, sort]);

  return (
    <div>
      <div className="mb-4 flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between">
        <div className="flex items-center gap-3">
          <h2 className="text-lg font-bold text-ink">Applicants</h2>
          <span className="rounded-full bg-brand/10 px-3 py-1 text-sm font-bold text-brand">
            {apps.length}
          </span>
        </div>
        <label className="flex items-center gap-2 text-sm text-muted">
          Sort
          <select
            value={sort}
            onChange={(e) => setSort(e.target.value)}
            className="rounded-lg border border-gray-300 bg-white px-2 py-1.5 text-sm text-ink outline-none focus:border-brand focus:ring-1 focus:ring-brand"
          >
            {SORTS.map((s) => (
              <option key={s.key} value={s.key}>{s.label}</option>
            ))}
          </select>
        </label>
      </div>

      <div className="mb-4 flex flex-wrap gap-2">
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

      {state === "loading" && <p className="text-muted">Loading applicants…</p>}
      {state === "error" && (
        <div className="rounded-lg border border-red-200 bg-red-50 px-4 py-3 text-sm text-red-600">
          Could not load applicants (is this your job?).
        </div>
      )}
      {state === "ready" && shown.length === 0 && (
        <Card className="p-10 text-center text-muted">No applicants in this view.</Card>
      )}
      {state === "ready" && shown.length > 0 && (
        <Card className="divide-y divide-gray-100">
          {shown.map((a) => (
            <ApplicantMatchCard key={a.application_id} applicant={a} onStatusChange={changeStatus} />
          ))}
        </Card>
      )}
    </div>
  );
}
