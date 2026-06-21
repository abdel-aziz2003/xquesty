/*
 * src/pages/CandidateJobDetailsPage.jsx
 * =====================================
 * MVC ROLE: VIEW + inline CONTROLLER (frontend). The candidate-facing full job
 * details page (/candidate/jobs/:id). Shows the company, the full description,
 * required skills, an Overview sidebar, the candidate's live match score and a
 * "why this job matches you" breakdown, plus an Apply action
 * (GET /candidate/jobs/{id}). Built to match the approved Stitch "Job Details"
 * design.
 */

import { useEffect, useState } from "react";
import { useNavigate, useParams } from "react-router-dom";

import { useAuth } from "../context/AuthContext";
import DashboardLayout from "../components/dashboard/DashboardLayout";
import CandidateProfileDropdown from "../components/dashboard/CandidateProfileDropdown";
import { Card } from "../components/dashboard/DashboardWidgets";
import { Icon } from "../components/dashboard/DashboardIcons";
import { candidateMobileNav, candidateNav, makeGo } from "../components/dashboard/candidateChrome";
import { getCandidateJob, resolveAvatarUrl } from "../services/candidateApi";
import { fmtSalary } from "../utils/jobFormat";

function Row({ label, value }) {
  return (
    <div className="flex items-center justify-between gap-3">
      <dt className="text-muted">{label}</dt>
      <dd className="font-semibold capitalize text-ink">{value || "—"}</dd>
    </div>
  );
}

export default function CandidateJobDetailsPage() {
  const { id } = useParams();
  const { user } = useAuth();
  const navigate = useNavigate();
  const go = makeGo(navigate);

  const [job, setJob] = useState(null);
  const [state, setState] = useState("loading");

  useEffect(() => {
    let active = true;
    getCandidateJob(id)
      .then((d) => active && (setJob(d), setState("ready")))
      .catch(() => active && setState("error"));
    return () => {
      active = false;
    };
  }, [id]);

  const meta = job
    ? [job.location, job.employment_type, job.experience_level].filter(Boolean).join(" · ")
    : "";
  const score = job ? Math.round(job.match_score ?? 0) : 0;

  return (
    <DashboardLayout
      title="Job Details"
      subtitle="Candidate"
      searchPlaceholder="Search jobs…"
      nav={candidateNav("jobs")}
      mobileNav={candidateMobileNav("jobs")}
      user={{ name: user?.email?.split("@")[0] || "Candidate", roleLabel: "Candidate" }}
      onNavigate={(item) => go(item.key)}
      profileMenu={<CandidateProfileDropdown />}
    >
      <button onClick={() => navigate("/recommendations")} className="mb-4 text-sm font-semibold text-brand hover:underline">
        ← Back to Recommended Jobs
      </button>

      {state === "loading" && <p className="text-muted">Loading…</p>}
      {state === "error" && (
        <div className="rounded-lg border border-red-200 bg-red-50 px-4 py-3 text-sm text-red-600">
          Could not load this job.
        </div>
      )}

      {state === "ready" && job && (
        <div className="space-y-6 lg:space-y-8">
          {/* Header */}
          <Card className="flex flex-col gap-5 p-6 sm:flex-row sm:items-start sm:justify-between">
            <div className="flex min-w-0 items-start gap-4">
              {job.company_logo_url ? (
                <img src={resolveAvatarUrl(job.company_logo_url)} alt="" className="h-14 w-14 flex-shrink-0 rounded-xl object-cover ring-1 ring-gray-100" />
              ) : (
                <span className="grid h-14 w-14 flex-shrink-0 place-items-center rounded-xl bg-brand/10 text-brand">
                  <Icon name="company" className="h-7 w-7" />
                </span>
              )}
              <div className="min-w-0">
                <h1 className="text-2xl font-black text-ink">{job.title}</h1>
                <p className="font-semibold text-muted">{job.company_name || "Company"}</p>
                {meta && <p className="mt-0.5 text-muted">{meta}</p>}
                {(job.salary_min || job.salary_max) && (
                  <p className="mt-1 font-semibold text-ink">{fmtSalary(job.salary_min, job.salary_max)}</p>
                )}
              </div>
            </div>
            <div className="flex flex-shrink-0 items-center gap-4">
              <div className="text-center">
                <span className="grid h-16 w-16 place-items-center rounded-full bg-brand/10 text-lg font-black text-brand">
                  {score}%
                </span>
                <p className="mt-1 text-[11px] font-bold uppercase tracking-wide text-muted">Match</p>
              </div>
              <button
                onClick={() => navigate(`/jobs/${job.id}/apply`)}
                disabled={job.already_applied}
                className="rounded-full bg-brand px-6 py-2.5 text-sm font-bold text-white shadow-md shadow-brand/20 transition hover:bg-brand-dark disabled:opacity-60"
              >
                {job.already_applied ? "Applied" : "Apply now"}
              </button>
            </div>
          </Card>

          <div className="grid grid-cols-1 gap-6 lg:grid-cols-12 lg:gap-8">
            <div className="space-y-6 lg:col-span-8 lg:space-y-8">
              {/* Why this matches */}
              <Card className="p-6">
                <h2 className="mb-3 text-lg font-bold text-ink">Why this job matches you</h2>
                <p className="text-muted">{job.match_explanation || "Match insights appear once you upload a CV."}</p>
                {Array.isArray(job.matched_skills) && job.matched_skills.length > 0 && (
                  <div className="mt-3 flex flex-wrap gap-2">
                    {job.matched_skills.map((s) => (
                      <span key={s} className="rounded-full bg-accent/15 px-3 py-1 text-sm font-medium text-accent">✓ {s}</span>
                    ))}
                  </div>
                )}
              </Card>

              <Card className="p-6">
                <h2 className="mb-3 text-lg font-bold text-ink">Job Description</h2>
                {job.description ? (
                  <p className="whitespace-pre-line text-muted">{job.description}</p>
                ) : (
                  <p className="text-muted">No description provided.</p>
                )}
              </Card>

              <Card className="p-6">
                <h2 className="mb-3 text-lg font-bold text-ink">Required Skills</h2>
                {Array.isArray(job.required_skills) && job.required_skills.length > 0 ? (
                  <div className="flex flex-wrap gap-2">
                    {job.required_skills.map((s) => (
                      <span key={s} className="rounded-full bg-brand/10 px-3 py-1 text-sm font-medium text-brand">{s}</span>
                    ))}
                  </div>
                ) : (
                  <p className="text-muted">No skills listed.</p>
                )}
              </Card>
            </div>

            <div className="space-y-6 lg:col-span-4">
              <Card className="p-6">
                <h2 className="mb-4 text-lg font-bold text-ink">Overview</h2>
                <dl className="space-y-3 text-sm">
                  <Row label="Employment" value={job.employment_type} />
                  <Row label="Experience" value={job.experience_level} />
                  <Row label="Location" value={job.location} />
                  <Row label="Salary" value={fmtSalary(job.salary_min, job.salary_max)} />
                </dl>
              </Card>

              {(job.company_website || job.company_location || job.company_description) && (
                <Card className="p-6">
                  <h2 className="mb-3 text-lg font-bold text-ink">About {job.company_name || "the company"}</h2>
                  {job.company_description && <p className="text-sm text-muted">{job.company_description}</p>}
                  {job.company_location && <p className="mt-2 text-sm text-muted">📍 {job.company_location}</p>}
                  {job.company_website && (
                    <a href={job.company_website} target="_blank" rel="noopener noreferrer" className="mt-2 inline-block text-sm font-semibold text-brand hover:underline">
                      Visit website
                    </a>
                  )}
                </Card>
              )}
            </div>
          </div>
        </div>
      )}
    </DashboardLayout>
  );
}
