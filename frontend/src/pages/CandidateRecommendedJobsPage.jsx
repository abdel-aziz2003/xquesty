/*
 * src/pages/CandidateRecommendedJobsPage.jsx
 * ==========================================
 * MVC ROLE: VIEW + inline CONTROLLER (frontend). The candidate "Recommended
 * Jobs" page (/recommendations). Lists OPEN jobs ranked by the candidate's live
 * match score, with a SEARCH bar (title / company / location / skills /
 * description) plus location & skills filters and pagination
 * (GET /candidate/recommended-jobs). Cards open the candidate Job Details page.
 *
 * Built to match the approved Stitch "Recommended Jobs" design.
 */

import { useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";

import { useAuth } from "../context/AuthContext";
import DashboardLayout from "../components/dashboard/DashboardLayout";
import CandidateProfileDropdown from "../components/dashboard/CandidateProfileDropdown";
import { Card } from "../components/dashboard/DashboardWidgets";
import { Icon, IconSearch } from "../components/dashboard/DashboardIcons";
import { candidateMobileNav, candidateNav, makeGo } from "../components/dashboard/candidateChrome";
import { getRecommendedJobs, resolveAvatarUrl } from "../services/candidateApi";
import { fmtSalary } from "../utils/jobFormat";

const LIMIT = 10;

/** Circular match-score badge tone by strength. */
function scoreTone(score) {
  if (score >= 75) return "bg-accent/15 text-accent";
  if (score >= 50) return "bg-brand/10 text-brand";
  return "bg-gray-100 text-muted";
}

function JobCard({ job, top, onView, onApply }) {
  const meta = [job.location, job.employment_type, job.experience_level].filter(Boolean).join(" · ");
  const score = Math.round(job.match_score ?? 0);
  return (
    <Card className={`p-5 transition-all hover:border-brand/30 hover:shadow-md ${top ? "ring-1 ring-brand/30" : ""}`}>
      {top && (
        <span className="mb-3 inline-block rounded-full bg-brand px-3 py-0.5 text-[11px] font-bold text-white">
          Best match
        </span>
      )}
      <div className="flex items-start gap-4">
        {job.company_logo_url ? (
          <img src={resolveAvatarUrl(job.company_logo_url)} alt="" className="h-12 w-12 flex-shrink-0 rounded-xl object-cover ring-1 ring-gray-100" />
        ) : (
          <span className="grid h-12 w-12 flex-shrink-0 place-items-center rounded-xl bg-brand/10 text-brand">
            <Icon name="company" className="h-6 w-6" />
          </span>
        )}
        <div className="min-w-0 flex-1">
          <h3 className="truncate text-lg font-bold text-ink">{job.title}</h3>
          <p className="text-sm font-semibold text-muted">{job.company_name || "Company"}</p>
          {meta && <p className="mt-0.5 text-sm text-muted">{meta}</p>}
          {(job.salary_min || job.salary_max) && (
            <p className="mt-1 text-sm font-semibold text-ink">{fmtSalary(job.salary_min, job.salary_max)}</p>
          )}
        </div>
        <span className={`grid h-14 w-14 flex-shrink-0 place-items-center rounded-full text-sm font-black ${scoreTone(score)}`}>
          {score}%
        </span>
      </div>

      {Array.isArray(job.required_skills) && job.required_skills.length > 0 && (
        <div className="mt-4 flex flex-wrap gap-2">
          {job.required_skills.slice(0, 6).map((s) => (
            <span key={s} className="rounded-full bg-surface px-3 py-1 text-xs font-medium text-muted">{s}</span>
          ))}
        </div>
      )}

      <div className="mt-4 flex flex-wrap gap-2">
        <button onClick={() => onView(job.id)} className="rounded-full border border-brand px-5 py-2 text-sm font-semibold text-brand transition hover:bg-brand/5">
          View details
        </button>
        <button
          onClick={() => onApply(job.id)}
          disabled={job.already_applied}
          className="rounded-full bg-brand px-5 py-2 text-sm font-bold text-white transition hover:bg-brand-dark disabled:opacity-60"
        >
          {job.already_applied ? "Applied" : "Apply"}
        </button>
      </div>
    </Card>
  );
}

export default function CandidateRecommendedJobsPage() {
  const { user } = useAuth();
  const navigate = useNavigate();
  const go = makeGo(navigate);

  const [search, setSearch] = useState("");
  const [location, setLocation] = useState("");
  const [skills, setSkills] = useState("");
  const [page, setPage] = useState(1);

  const [data, setData] = useState({ items: [], total: 0, page: 1, pages: 0 });
  const [state, setState] = useState("loading");

  // Fetch helper used by event handlers (never called synchronously in an effect).
  const fetchJobs = (p) =>
    getRecommendedJobs({ search, location, skills, page: p, limit: LIMIT })
      .then((d) => (setData(d), setState("ready")))
      .catch(() => setState("error"));

  // Initial load + whenever the page changes. setState only happens in the async
  // promise callbacks (loading is shown by the event handlers below).
  useEffect(() => {
    let active = true;
    getRecommendedJobs({ search, location, skills, page, limit: LIMIT })
      .then((d) => active && (setData(d), setState("ready")))
      .catch(() => active && setState("error"));
    return () => {
      active = false;
    };
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [page]);

  const onSearch = (e) => {
    e.preventDefault();
    setState("loading");
    if (page !== 1) setPage(1); // triggers reload via effect
    else fetchJobs(1);
  };

  const goToPage = (p) => {
    setState("loading");
    setPage(p);
  };

  return (
    <DashboardLayout
      title="Recommended Jobs"
      subtitle="Candidate"
      searchPlaceholder="Search jobs…"
      nav={candidateNav("jobs")}
      mobileNav={candidateMobileNav("jobs")}
      user={{ name: user?.email?.split("@")[0] || "Candidate", roleLabel: "Candidate" }}
      onNavigate={(item) => go(item.key)}
      profileMenu={<CandidateProfileDropdown />}
    >
      <section className="mb-6">
        <h1 className="text-2xl font-black text-ink sm:text-3xl">Recommended for you</h1>
        <p className="mt-1 text-muted">Open jobs ranked by how well they match your CV and skills.</p>
      </section>

      {/* Search + filters */}
      <form onSubmit={onSearch} className="mb-6 space-y-3">
        <div className="relative">
          <IconSearch className="absolute left-4 top-1/2 h-5 w-5 -translate-y-1/2 text-muted" />
          <input
            value={search}
            onChange={(e) => setSearch(e.target.value)}
            placeholder="Search by job title, company, location, or skills"
            className="w-full rounded-full border border-gray-200 bg-white py-3 pl-12 pr-4 text-sm text-ink outline-none focus:border-brand focus:ring-2 focus:ring-brand/30"
          />
        </div>
        <div className="flex flex-col gap-3 sm:flex-row">
          <input
            value={location}
            onChange={(e) => setLocation(e.target.value)}
            placeholder="Location"
            className="w-full rounded-full border border-gray-200 bg-white px-4 py-2.5 text-sm text-ink outline-none focus:border-brand focus:ring-2 focus:ring-brand/30 sm:w-48"
          />
          <input
            value={skills}
            onChange={(e) => setSkills(e.target.value)}
            placeholder="Skills (comma-separated)"
            className="w-full flex-1 rounded-full border border-gray-200 bg-white px-4 py-2.5 text-sm text-ink outline-none focus:border-brand focus:ring-2 focus:ring-brand/30"
          />
          <button type="submit" className="rounded-full bg-brand px-6 py-2.5 text-sm font-bold text-white transition hover:bg-brand-dark">
            Search
          </button>
        </div>
      </form>

      {state === "loading" && <p className="text-muted">Loading…</p>}
      {state === "error" && (
        <div className="rounded-lg border border-red-200 bg-red-50 px-4 py-3 text-sm text-red-600">
          Could not load recommendations.
        </div>
      )}
      {state === "ready" && data.items.length === 0 && (
        <Card className="p-10 text-center text-muted">
          No matching jobs found. Try a different search, or upload a CV so we can match you better.
        </Card>
      )}

      {state === "ready" && data.items.length > 0 && (
        <>
          <p className="mb-4 text-sm text-muted">{data.total} job{data.total === 1 ? "" : "s"} found</p>
          <div className="space-y-4">
            {data.items.map((job, i) => (
              <JobCard
                key={job.id}
                job={job}
                top={page === 1 && i === 0}
                onView={(id) => navigate(`/candidate/jobs/${id}`)}
                onApply={(id) => navigate(`/jobs/${id}/apply`)}
              />
            ))}
          </div>

          {data.pages > 1 && (
            <div className="mt-8 flex items-center justify-center gap-3">
              <button
                onClick={() => goToPage(Math.max(1, page - 1))}
                disabled={page <= 1}
                className="rounded-full border border-gray-200 px-4 py-2 text-sm font-semibold text-ink transition hover:bg-surface disabled:opacity-50"
              >
                Previous
              </button>
              <span className="text-sm text-muted">Page {data.page} of {data.pages}</span>
              <button
                onClick={() => goToPage(Math.min(data.pages, page + 1))}
                disabled={page >= data.pages}
                className="rounded-full border border-gray-200 px-4 py-2 text-sm font-semibold text-ink transition hover:bg-surface disabled:opacity-50"
              >
                Next
              </button>
            </div>
          )}
        </>
      )}
    </DashboardLayout>
  );
}
