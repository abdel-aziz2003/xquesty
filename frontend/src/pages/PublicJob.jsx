/*
 * src/pages/PublicJob.jsx
 * =======================
 * MVC ROLE: VIEW (frontend). The PUBLIC job posting page shown for a shared slug
 * (no app chrome, no auth). Loads via publicApi.getPublicJob and renders the job
 * + an anonymous apply form. Route /public/jobs/:slug (outside RequireAuth).
 */

import { useEffect, useState } from "react";
import { useParams } from "react-router-dom";

import PublicApplicationFlow from "../components/public/PublicApplicationFlow";
import { getPublicJob } from "../services/publicApi";
import { fmtSalary } from "../utils/jobFormat";

export default function PublicJob() {
  const { slug } = useParams();
  const [job, setJob] = useState(null);
  const [state, setState] = useState("loading");

  useEffect(() => {
    let active = true;
    getPublicJob(slug)
      .then((j) => active && (setJob(j), setState("ready")))
      .catch(() => active && setState("error"));
    return () => {
      active = false;
    };
  }, [slug]);

  return (
    <div className="min-h-screen bg-surface">
      {/* slim public top bar */}
      <header className="flex items-center justify-between border-b border-gray-100 bg-white px-6 py-4">
        <div className="flex items-center gap-2 text-xl font-black text-brand">
          <span className="grid h-8 w-8 place-items-center rounded-lg bg-brand text-white">X</span>
          XQuesty
        </div>
        <span className="text-sm text-muted">Powered by XQuesty</span>
      </header>

      <main className="mx-auto max-w-3xl px-4 py-10 sm:px-6">
        {state === "loading" && <p className="text-muted">Loading…</p>}
        {state === "error" && (
          <div className="rounded-2xl border border-gray-100 bg-white p-10 text-center">
            <h1 className="text-xl font-bold text-ink">Job not available</h1>
            <p className="mt-2 text-muted">This job link is invalid or the role has closed.</p>
          </div>
        )}

        {state === "ready" && job && (
          <div className="space-y-6">
            <section className="rounded-2xl border border-gray-100 bg-white p-6 shadow-sm sm:p-8">
              {job.company_name && <p className="font-semibold text-brand">{job.company_name}</p>}
              <h1 className="mt-1 text-2xl font-black text-ink sm:text-3xl">{job.title}</h1>
              <div className="mt-3 flex flex-wrap gap-2">
                {[job.location, job.employment_type, job.experience_level].filter(Boolean).map((c) => (
                  <span key={c} className="rounded-full bg-surface px-3 py-1 text-sm text-muted">{c}</span>
                ))}
              </div>
              {(job.salary_min || job.salary_max) && (
                <p className="mt-3 font-semibold text-ink">{fmtSalary(job.salary_min, job.salary_max)}</p>
              )}
              <a href="#apply" className="mt-5 inline-block rounded-full bg-brand px-6 py-2.5 font-bold text-white shadow-md shadow-brand/20 transition hover:bg-brand-dark">
                Apply now
              </a>
            </section>

            {job.description && (
              <section className="rounded-2xl border border-gray-100 bg-white p-6 shadow-sm sm:p-8">
                <h2 className="mb-3 text-lg font-bold text-ink">About the role</h2>
                <p className="whitespace-pre-line text-muted">{job.description}</p>
              </section>
            )}

            {Array.isArray(job.required_skills) && job.required_skills.length > 0 && (
              <section className="rounded-2xl border border-gray-100 bg-white p-6 shadow-sm sm:p-8">
                <h2 className="mb-3 text-lg font-bold text-ink">Required skills</h2>
                <div className="flex flex-wrap gap-2">
                  {job.required_skills.map((s) => (
                    <span key={s} className="rounded-full bg-brand/10 px-3 py-1 text-sm font-medium text-brand">{s}</span>
                  ))}
                </div>
              </section>
            )}

            <section id="apply" className="rounded-2xl border border-gray-100 bg-white p-6 shadow-sm sm:p-8">
              <PublicApplicationFlow job={job} slug={slug} />
            </section>
          </div>
        )}
      </main>
    </div>
  );
}
