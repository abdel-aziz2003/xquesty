/*
 * src/pages/JobOffers.jsx
 * =======================
 * MVC ROLE: VIEW (frontend) + inline CONTROLLER. The recruiter's Job Offers list,
 * rendered in the shared recruiter shell. Loads the recruiter's jobs from the
 * jobApi Model; client-side status filtering, per-job management actions
 * (copy public link, disable/enable, archive) and navigation are Controller
 * logic. Matches the approved Stitch "Job Offers" design.
 */

import { useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";

import { useAuth } from "../context/AuthContext";
import DashboardLayout from "../components/dashboard/DashboardLayout";
import RecruiterProfileDropdown from "../components/dashboard/RecruiterProfileDropdown";
import { Card } from "../components/dashboard/DashboardWidgets";
import { Icon, IconPlus } from "../components/dashboard/DashboardIcons";
import {
  makeGo,
  recruiterMobileNav,
  recruiterNav,
} from "../components/dashboard/recruiterChrome";
import { archiveJob, disableJob, enableJob, listMyJobs } from "../services/jobApi";
import { createPublicLink } from "../services/publicApi";
import { STATUS_BADGE, fmtSalary } from "../utils/jobFormat";

const FILTERS = ["all", "open", "draft", "closed", "archived"];

export default function JobOffers() {
  const { user } = useAuth();
  const navigate = useNavigate();
  const go = makeGo(navigate);

  const [jobs, setJobs] = useState([]);
  const [filter, setFilter] = useState("all");
  const [state, setState] = useState("loading"); // loading | ready | error
  const [toast, setToast] = useState("");

  const load = () =>
    listMyJobs()
      .then((data) => (setJobs(data), setState("ready")))
      .catch(() => setState("error"));

  useEffect(() => {
    load();
  }, []);

  const flash = (msg) => {
    setToast(msg);
    setTimeout(() => setToast(""), 2500);
  };

  const copyLink = async (job) => {
    try {
      const link = await createPublicLink(job.id);
      const url = `${window.location.origin}${link.path}`;
      await navigator.clipboard?.writeText(url);
      flash("Public link copied to clipboard.");
    } catch {
      flash("Could not copy the link.");
    }
  };

  const onDisableToggle = async (job) => {
    const updated = job.is_active ? await disableJob(job.id) : await enableJob(job.id);
    setJobs((prev) => prev.map((j) => (j.id === job.id ? updated : j)));
    flash(updated.is_active ? "Job enabled." : "Job disabled.");
  };

  const onArchive = async (job) => {
    if (!window.confirm("Archive this job? It will be hidden from the public link.")) return;
    const updated = await archiveJob(job.id);
    setJobs((prev) => prev.map((j) => (j.id === job.id ? updated : j)));
    flash("Job archived.");
  };

  const shown = filter === "all" ? jobs : jobs.filter((j) => j.status === filter);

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
      <section className="mb-6 flex flex-col gap-4 sm:flex-row sm:items-end sm:justify-between">
        <div>
          <h1 className="text-2xl font-black text-ink sm:text-3xl">Job Offers</h1>
          <p className="mt-1 text-muted">Manage your open roles and shareable links.</p>
        </div>
        <button
          onClick={() => navigate("/jobs/new")}
          className="flex items-center justify-center gap-2 rounded-full bg-brand px-6 py-2.5 font-bold text-white shadow-md shadow-brand/20 transition hover:bg-brand-dark"
        >
          <IconPlus className="h-5 w-5" /> New Job
        </button>
      </section>

      {toast && (
        <div className="mb-4 rounded-xl border border-accent/30 bg-accent/5 px-4 py-2.5 text-sm font-semibold text-accent">
          {toast}
        </div>
      )}

      {/* status filter pills */}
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

      {state === "loading" && <p className="text-muted">Loading jobs…</p>}
      {state === "error" && (
        <div className="rounded-lg border border-red-200 bg-red-50 px-4 py-3 text-sm text-red-600">
          Could not load your jobs. Please try again.
        </div>
      )}

      {state === "ready" && shown.length === 0 && (
        <Card className="p-10 text-center">
          <p className="text-muted">No jobs here yet.</p>
          <button
            onClick={() => navigate("/jobs/new")}
            className="mt-4 rounded-full bg-brand px-5 py-2.5 text-sm font-bold text-white hover:bg-brand-dark"
          >
            Post your first job
          </button>
        </Card>
      )}

      <div className="space-y-4">
        {shown.map((job) => (
          <Card key={job.id} className="p-5 transition-all hover:border-brand/30">
            <div className="flex flex-col gap-3 lg:flex-row lg:items-start lg:justify-between">
              <div className="min-w-0">
                <div className="flex flex-wrap items-center gap-2">
                  <h3 className="truncate text-lg font-bold text-ink">{job.title}</h3>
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
                <p className="mt-1 text-sm text-muted">
                  {[job.location, job.employment_type, job.experience_level].filter(Boolean).join(" · ")}
                </p>
                {(job.salary_min || job.salary_max) && (
                  <p className="mt-1 text-sm font-semibold text-ink">
                    {fmtSalary(job.salary_min, job.salary_max)}
                  </p>
                )}
                {Array.isArray(job.required_skills) && job.required_skills.length > 0 && (
                  <div className="mt-2 flex flex-wrap gap-1.5">
                    {job.required_skills.slice(0, 5).map((s) => (
                      <span key={s} className="rounded-md bg-surface px-2 py-0.5 text-xs text-muted">
                        {s}
                      </span>
                    ))}
                  </div>
                )}
              </div>

              {/* management actions */}
              <div className="flex flex-shrink-0 flex-wrap items-center gap-2">
                <button
                  onClick={() => navigate(`/jobs/${job.id}`)}
                  className="rounded-lg bg-brand px-4 py-2 text-sm font-bold text-white transition hover:bg-brand-dark"
                >
                  View
                </button>
                <button
                  onClick={() => copyLink(job)}
                  className="flex items-center gap-1 rounded-lg border border-gray-200 px-3 py-2 text-sm font-semibold text-ink transition hover:bg-surface"
                  title="Copy public link"
                >
                  <Icon name="link" className="h-4 w-4" /> Copy link
                </button>
                <button
                  onClick={() => navigate(`/jobs/${job.id}/edit`)}
                  className="grid h-9 w-9 place-items-center rounded-lg text-muted transition hover:bg-surface hover:text-brand"
                  title="Edit"
                >
                  <Icon name="edit" className="h-5 w-5" />
                </button>
                {job.status !== "archived" && (
                  <button
                    onClick={() => onDisableToggle(job)}
                    className="rounded-lg border border-gray-200 px-3 py-2 text-sm font-semibold text-ink transition hover:bg-surface"
                  >
                    {job.is_active ? "Disable" : "Enable"}
                  </button>
                )}
                {job.status !== "archived" && (
                  <button
                    onClick={() => onArchive(job)}
                    className="rounded-lg border border-amber-200 px-3 py-2 text-sm font-semibold text-amber-700 transition hover:bg-amber-50"
                  >
                    Archive
                  </button>
                )}
              </div>
            </div>
          </Card>
        ))}
      </div>
    </DashboardLayout>
  );
}
