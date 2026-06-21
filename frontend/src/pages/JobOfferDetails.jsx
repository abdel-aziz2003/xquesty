/*
 * src/pages/JobOfferDetails.jsx
 * =============================
 * MVC ROLE: VIEW (frontend) + inline CONTROLLER. Shows one job offer in the
 * recruiter shell with full management: edit, disable/enable, archive, delete,
 * the shareable public-link card (copy + regenerate) and the applicants list
 * (candidate summary + matching score + status update + view profile). Loads from
 * the jobApi Model; mutations + navigation are Controller logic. Matches the
 * approved Stitch "Job Details + Applicants" design.
 */

import { useEffect, useState } from "react";
import { useNavigate, useParams } from "react-router-dom";

import { useAuth } from "../context/AuthContext";
import DashboardLayout from "../components/dashboard/DashboardLayout";
import RecruiterProfileDropdown from "../components/dashboard/RecruiterProfileDropdown";
import { Card } from "../components/dashboard/DashboardWidgets";
import {
  makeGo,
  recruiterMobileNav,
  recruiterNav,
} from "../components/dashboard/recruiterChrome";
import JobPublicLinkCard from "../components/recruiter/JobPublicLinkCard";
import ApplicantsList from "../components/recruiter/ApplicantsList";
import { archiveJob, deleteJob, disableJob, enableJob, getJob } from "../services/jobApi";
import { STATUS_BADGE, fmtSalary } from "../utils/jobFormat";

export default function JobOfferDetails() {
  const { id } = useParams();
  const { user } = useAuth();
  const navigate = useNavigate();
  const go = makeGo(navigate);

  const [job, setJob] = useState(null);
  const [state, setState] = useState("loading"); // loading | ready | error

  const load = () =>
    getJob(id)
      .then((data) => (setJob(data), setState("ready")))
      .catch(() => setState("error"));

  useEffect(() => {
    load();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [id]);

  const onDisableToggle = async () => {
    const updated = job.is_active ? await disableJob(id) : await enableJob(id);
    setJob(updated);
  };

  const onArchive = async () => {
    if (!window.confirm("Archive this job? It will be hidden from the public link.")) return;
    const updated = await archiveJob(id);
    setJob(updated);
  };

  const onDelete = async () => {
    if (!window.confirm("Delete this job posting? This cannot be undone.")) return;
    await deleteJob(id);
    navigate("/jobs");
  };

  const meta = job
    ? [job.location, job.employment_type, job.experience_level].filter(Boolean).join(" · ")
    : "";

  return (
    <DashboardLayout
      title="Job Offers"
      subtitle="Recruiter"
      searchPlaceholder="Search jobs…"
      nav={recruiterNav("jobs")}
      mobileNav={recruiterMobileNav("jobs")}
      sidebarCta={{ label: "Post a Job", onClick: () => navigate("/jobs/new") }}
      user={{ name: user?.email?.split("@")[0] || "Recruiter", roleLabel: "Recruiter" }}
      onNavigate={(item) => go(item.key)}
      profileMenu={<RecruiterProfileDropdown />}
    >
      <button onClick={() => navigate("/jobs")} className="mb-4 text-sm font-semibold text-brand hover:underline">
        ← Back to Job Offers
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
          <Card className="flex flex-col gap-4 p-6 sm:flex-row sm:items-start sm:justify-between">
            <div className="min-w-0">
              <div className="flex flex-wrap items-center gap-3">
                <h1 className="text-2xl font-black text-ink">{job.title}</h1>
                <span className={`rounded-full px-2.5 py-0.5 text-[11px] font-bold capitalize ${STATUS_BADGE[job.status]}`}>
                  {job.status}
                </span>
                {!job.is_active && job.status !== "archived" && (
                  <span className="rounded-full bg-gray-100 px-2.5 py-0.5 text-[11px] font-bold text-muted">disabled</span>
                )}
                <span className="rounded-full bg-brand/10 px-2.5 py-0.5 text-[11px] font-bold text-brand">
                  {job.applicants_count ?? 0} applicant{(job.applicants_count ?? 0) === 1 ? "" : "s"}
                </span>
              </div>
              {meta && <p className="mt-1 text-muted">{meta}</p>}
              {(job.salary_min || job.salary_max) && (
                <p className="mt-1 font-semibold text-ink">{fmtSalary(job.salary_min, job.salary_max)}</p>
              )}
            </div>
            <div className="flex flex-shrink-0 flex-wrap gap-2">
              <button onClick={() => navigate(`/jobs/${job.id}/matching`)} className="rounded-lg border border-brand px-4 py-2 text-sm font-semibold text-brand hover:bg-brand/5">
                AI Matches
              </button>
              <button onClick={() => navigate(`/jobs/${job.id}/edit`)} className="rounded-lg border border-gray-200 px-4 py-2 text-sm font-semibold text-ink hover:bg-surface">
                Edit
              </button>
              {job.status !== "archived" && (
                <button onClick={onDisableToggle} className="rounded-lg border border-gray-200 px-4 py-2 text-sm font-semibold text-ink hover:bg-surface">
                  {job.is_active ? "Disable" : "Enable"}
                </button>
              )}
              {job.status !== "archived" && (
                <button onClick={onArchive} className="rounded-lg border border-amber-200 px-4 py-2 text-sm font-semibold text-amber-700 hover:bg-amber-50">
                  Archive
                </button>
              )}
              <button onClick={onDelete} className="rounded-lg border border-red-200 px-4 py-2 text-sm font-semibold text-red-600 hover:bg-red-50">
                Delete
              </button>
            </div>
          </Card>

          {/* Public link */}
          <JobPublicLinkCard jobId={job.id} initialSlug={job.public_slug} />

          <div className="grid grid-cols-1 gap-6 lg:grid-cols-12 lg:gap-8">
            <div className="space-y-6 lg:col-span-8 lg:space-y-8">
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
                      <span key={s} className="rounded-full bg-brand/10 px-3 py-1 text-sm font-medium text-brand">
                        {s}
                      </span>
                    ))}
                  </div>
                ) : (
                  <p className="text-muted">No skills listed.</p>
                )}
              </Card>
            </div>

            <div className="lg:col-span-4">
              <Card className="p-6">
                <h2 className="mb-4 text-lg font-bold text-ink">Overview</h2>
                <dl className="space-y-3 text-sm">
                  <Row label="Employment" value={job.employment_type} />
                  <Row label="Experience" value={job.experience_level} />
                  <Row label="Location" value={job.location} />
                  <Row label="Salary" value={fmtSalary(job.salary_min, job.salary_max)} />
                  <Row label="Status" value={job.status} />
                  <Row label="Visibility" value={job.is_active ? "Active" : "Disabled"} />
                </dl>
              </Card>
            </div>
          </div>

          {/* Applicants */}
          <Card className="p-6">
            <ApplicantsList jobId={job.id} />
          </Card>
        </div>
      )}
    </DashboardLayout>
  );
}

function Row({ label, value }) {
  return (
    <div className="flex items-center justify-between gap-3">
      <dt className="text-muted">{label}</dt>
      <dd className="font-semibold capitalize text-ink">{value || "—"}</dd>
    </div>
  );
}
