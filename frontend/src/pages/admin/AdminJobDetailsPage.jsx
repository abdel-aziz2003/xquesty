/*
 * src/pages/admin/AdminJobDetailsPage.jsx
 * =======================================
 * MVC ROLE: VIEW + inline CONTROLLER. Admin job detail: job info + company +
 * recruiter + applicants (with match score + candidate link) + matching scores.
 */

import { useEffect, useState } from "react";
import { useNavigate, useParams } from "react-router-dom";

import AdminShell from "../../components/admin/AdminShell";
import { Card } from "../../components/dashboard/DashboardWidgets";
import { ScoreBar } from "../../components/admin/ScoreBar";
import { scoreColor } from "../../utils/score";
import { deleteJob, getJob, jobApplications, jobMatching } from "../../services/adminJobsApi";

const APP_BADGE = {
  applied: "bg-blue-50 text-blue-600",
  reviewing: "bg-amber-50 text-amber-600",
  shortlisted: "bg-brand/10 text-brand",
  rejected: "bg-red-50 text-red-600",
  accepted: "bg-accent/15 text-accent",
};

export default function AdminJobDetailsPage() {
  const { id } = useParams();
  const navigate = useNavigate();
  const [job, setJob] = useState(null);
  const [apps, setApps] = useState([]);
  const [matching, setMatching] = useState([]);
  const [state, setState] = useState("loading");

  useEffect(() => {
    Promise.all([getJob(id), jobApplications(id), jobMatching(id)])
      .then(([j, a, m]) => { setJob(j); setApps(a); setMatching(m); setState("ready"); })
      .catch(() => setState("error"));
  }, [id]);

  const remove = async () => {
    if (!window.confirm(`Delete job "${job.title}"?`)) return;
    await deleteJob(id);
    navigate("/admin/jobs");
  };

  if (state === "loading") return <AdminShell active="jobs" title="Job"><p className="text-muted">Loading…</p></AdminShell>;
  if (state === "error" || !job) return <AdminShell active="jobs" title="Job"><div className="rounded-lg border border-red-200 bg-red-50 px-4 py-3 text-sm text-red-600">Job not found.</div></AdminShell>;

  return (
    <AdminShell active="jobs" title="Job details">
      <button onClick={() => navigate("/admin/jobs")} className="mb-4 text-sm font-semibold text-brand hover:underline">← Jobs</button>

      <Card className="mb-6 p-6">
        <div className="flex flex-col gap-4 sm:flex-row sm:items-start sm:justify-between">
          <div>
            <h1 className="text-2xl font-black text-ink">{job.title}</h1>
            <p className="mt-1 text-sm text-muted">
              {job.company?.name || job.company_name} · {job.recruiter?.full_name || job.recruiter_name || job.recruiter?.email}
            </p>
            <div className="mt-2 flex flex-wrap gap-2 text-[11px] text-muted">
              {job.location && <span>{job.location}</span>}
              {job.employment_type && <span>· {job.employment_type}</span>}
              {(job.salary_min || job.salary_max) && <span>· {job.salary_min || "?"}–{job.salary_max || "?"}</span>}
              <span>· {job.applicants_count} applicants</span>
              {job.avg_match != null && <span>· {Math.round(job.avg_match)}% avg match</span>}
            </div>
          </div>
          <div className="flex gap-2">
            <span className="self-start rounded-full bg-brand/10 px-3 py-1 text-xs font-bold capitalize text-brand">{job.status}</span>
            <button onClick={remove} className="rounded-lg border border-red-200 px-3 py-1.5 text-sm font-semibold text-red-600 hover:bg-red-50">Delete</button>
          </div>
        </div>
        {job.description && <p className="mt-4 whitespace-pre-wrap text-sm text-ink">{job.description}</p>}
      </Card>

      <Card className="mb-6 overflow-hidden">
        <div className="border-b border-gray-100 p-5"><h2 className="text-lg font-bold text-ink">Applicants ({apps.length})</h2></div>
        {apps.length === 0 ? <p className="p-6 text-center text-sm text-muted">No applicants yet.</p> : (
          <div className="divide-y divide-gray-100">
            {apps.map((a) => (
              <div key={a.application_id} className="flex items-center justify-between gap-3 p-4">
                <div className="min-w-0">
                  <p className="truncate text-sm font-bold text-ink">{a.name || "—"}</p>
                  <p className="truncate text-[11px] text-muted">{a.email} · {a.source}</p>
                </div>
                <div className="flex items-center gap-3">
                  {a.match_score != null && <span className={`text-xs font-bold ${scoreColor(a.match_score)}`}>{Math.round(a.match_score)}%</span>}
                  <span className={`rounded-full px-2.5 py-0.5 text-[11px] font-bold capitalize ${APP_BADGE[a.status] || "bg-gray-100 text-muted"}`}>{a.status}</span>
                  {a.candidate_id && <button onClick={() => navigate(`/admin/users/${a.candidate_id}`)} className="text-xs font-semibold text-brand hover:underline">Profile</button>}
                </div>
              </div>
            ))}
          </div>
        )}
      </Card>

      <Card className="overflow-hidden">
        <div className="border-b border-gray-100 p-5"><h2 className="text-lg font-bold text-ink">Matching scores ({matching.length})</h2></div>
        {matching.length === 0 ? <p className="p-6 text-center text-sm text-muted">No matching records.</p> : (
          <div className="divide-y divide-gray-100">
            {matching.map((m) => (
              <div key={m.candidate_id} className="p-4">
                <div className="mb-2 flex items-center justify-between">
                  <p className="text-sm font-bold text-ink">{m.candidate_name || `Candidate #${m.candidate_id}`}</p>
                  <span className={`text-sm font-black ${scoreColor(m.score)}`}>{Math.round(m.score)}%</span>
                </div>
                <div className="grid grid-cols-1 gap-2 sm:grid-cols-3">
                  <ScoreBar label="Skills" value={m.skills_score} />
                  <ScoreBar label="Experience" value={m.experience_score} />
                  <ScoreBar label="Education" value={m.education_score} />
                </div>
                {m.explanation && <p className="mt-2 text-[11px] text-muted">{m.explanation}</p>}
              </div>
            ))}
          </div>
        )}
      </Card>
    </AdminShell>
  );
}
