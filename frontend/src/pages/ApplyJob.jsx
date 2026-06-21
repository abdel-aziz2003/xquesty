/*
 * src/pages/ApplyJob.jsx
 * ======================
 * MVC ROLE: VIEW (frontend) + inline CONTROLLER. Candidate apply form for a job:
 * shows the job summary + a cover-letter textarea; submit calls applicationApi.
 * Route: /jobs/:id/apply (candidate).
 */

import { useEffect, useState } from "react";
import { useNavigate, useParams } from "react-router-dom";

import { useAuth } from "../context/AuthContext";
import DashboardLayout from "../components/dashboard/DashboardLayout";
import { Card } from "../components/dashboard/DashboardWidgets";
import {
  candidateMobileNav,
  candidateNav,
  makeGo,
} from "../components/dashboard/candidateChrome";
import { getJob } from "../services/jobApi";
import { applyToJob } from "../services/applicationApi";

export default function ApplyJob() {
  const { id } = useParams();
  const { user, logout } = useAuth();
  const navigate = useNavigate();
  const go = makeGo(navigate);

  const [job, setJob] = useState(null);
  const [coverLetter, setCoverLetter] = useState("");
  const [state, setState] = useState("loading");
  const [error, setError] = useState("");
  const [submitting, setSubmitting] = useState(false);

  useEffect(() => {
    let active = true;
    getJob(id)
      .then((j) => active && (setJob(j), setState("ready")))
      .catch(() => active && setState("error"));
    return () => {
      active = false;
    };
  }, [id]);

  const onLogout = async () => {
    await logout();
    navigate("/");
  };

  const submit = async (e) => {
    e.preventDefault();
    setError("");
    setSubmitting(true);
    try {
      await applyToJob({ job_offer_id: id, cover_letter: coverLetter.trim() || undefined });
      navigate("/applications/me");
    } catch (err) {
      const detail = err?.response?.data?.detail;
      setError(typeof detail === "string" ? detail : "Could not submit your application.");
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <DashboardLayout
      title="Apply"
      subtitle="Candidate"
      searchPlaceholder="Search…"
      nav={candidateNav("jobs")}
      mobileNav={candidateMobileNav("jobs")}
      user={{ name: user?.email?.split("@")[0] || "Candidate", roleLabel: "Candidate" }}
      onNavigate={(item) => go(item.key)}
      onLogout={onLogout}
    >
      <button onClick={() => navigate(-1)} className="mb-4 text-sm font-semibold text-brand hover:underline">← Back</button>

      {state === "loading" && <p className="text-muted">Loading…</p>}
      {state === "error" && (
        <div className="rounded-lg border border-red-200 bg-red-50 px-4 py-3 text-sm text-red-600">Could not load this job.</div>
      )}

      {state === "ready" && job && (
        <div className="max-w-2xl">
          <h1 className="text-2xl font-black text-ink">Apply to {job.title}</h1>
          <p className="mt-1 text-muted">
            {[job.location, job.employment_type, job.experience_level].filter(Boolean).join(" · ")}
          </p>
          <Card className="mt-6 p-6 sm:p-8">
            <form onSubmit={submit} className="space-y-5">
              {error && (
                <div className="rounded-lg border border-red-200 bg-red-50 px-4 py-2 text-sm text-red-600">{error}</div>
              )}
              <div>
                <label htmlFor="cover" className="mb-1 block text-sm font-medium text-ink">
                  Cover letter <span className="text-muted">(optional)</span>
                </label>
                <textarea
                  id="cover"
                  rows={8}
                  value={coverLetter}
                  onChange={(e) => setCoverLetter(e.target.value)}
                  maxLength={5000}
                  placeholder="Why are you a great fit for this role?"
                  className="w-full rounded-lg border border-gray-300 px-3 py-2 outline-none focus:border-brand focus:ring-1 focus:ring-brand"
                />
              </div>
              <button
                type="submit"
                disabled={submitting}
                className="rounded-lg bg-brand px-6 py-2.5 font-semibold text-white transition hover:bg-brand-dark disabled:opacity-60"
              >
                {submitting ? "Submitting…" : "Submit application"}
              </button>
            </form>
          </Card>
        </div>
      )}
    </DashboardLayout>
  );
}
