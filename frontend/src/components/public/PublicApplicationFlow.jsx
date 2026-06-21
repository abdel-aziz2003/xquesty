/*
 * src/components/public/PublicApplicationFlow.jsx
 * ===============================================
 * MVC ROLE: VIEW + inline CONTROLLER (frontend). The role-aware apply section on
 * the public job page. It decides what to show based on the viewer:
 *
 *   - NOT logged in : "Apply" sends them to candidate login/register, remembering
 *                     this job page so they return here after auth (only candidate
 *                     accounts can apply). A secondary option lets them apply
 *                     without an account via the anonymous PublicApplicationForm.
 *   - CANDIDATE     : applies via POST /applications (linked to their account);
 *                     if they already applied, shows "Already applied".
 *   - RECRUITER     : blocked — "Recruiter accounts cannot apply to job offers."
 *   - ADMIN         : blocked — "Admin accounts cannot apply to job offers."
 *
 * Reads auth state from AuthContext; the redirect carries `state.from` so the
 * existing Login/Register flow returns the user to this exact page.
 */

import { useEffect, useState } from "react";
import { useLocation, useNavigate } from "react-router-dom";

import { useAuth } from "../../context/AuthContext";
import { applyToJob, listMyApplications } from "../../services/applicationApi";
import PublicApplicationForm from "./PublicApplicationForm";

export default function PublicApplicationFlow({ job, slug }) {
  const { user, loading } = useAuth();
  const navigate = useNavigate();
  const location = useLocation();

  const [applied, setApplied] = useState(false);
  const [submitting, setSubmitting] = useState(false);
  const [error, setError] = useState("");
  const [showAnon, setShowAnon] = useState(false);

  const isCandidate = user?.role === "candidate";

  // For a logged-in candidate, detect whether they already applied.
  useEffect(() => {
    if (!isCandidate || !job?.id) return;
    listMyApplications()
      .then((apps) =>
        setApplied(apps.some((a) => a.job_offer_id === job.id || a.job?.id === job.id))
      )
      .catch(() => {});
  }, [isCandidate, job?.id]);

  // Send guests to auth, remembering this page so they come back here.
  const goAuth = (path) => navigate(path, { state: { from: location } });

  const apply = async () => {
    setSubmitting(true);
    setError("");
    try {
      await applyToJob({ job_offer_id: job.id });
      setApplied(true);
    } catch (err) {
      if (err?.response?.status === 409) {
        setApplied(true);
      } else {
        const detail = err?.response?.data?.detail;
        setError(typeof detail === "string" ? detail : "Could not submit your application.");
      }
    } finally {
      setSubmitting(false);
    }
  };

  if (loading) {
    return <p className="text-muted">Loading…</p>;
  }

  // --- Recruiter / admin: blocked --------------------------------------
  if (user && (user.role === "recruiter" || user.role === "admin")) {
    const label = user.role === "recruiter" ? "Recruiter" : "Admin";
    return (
      <div className="rounded-2xl border border-amber-200 bg-amber-50 p-6 text-center">
        <h3 className="text-lg font-bold text-amber-800">Applications are for candidates</h3>
        <p className="mt-1 text-sm text-amber-700">{label} accounts cannot apply to job offers.</p>
      </div>
    );
  }

  // --- Candidate -------------------------------------------------------
  if (isCandidate) {
    if (applied) {
      return (
        <div className="rounded-2xl border border-accent/30 bg-accent/5 p-6 text-center">
          <h3 className="text-lg font-bold text-ink">Already applied ✓</h3>
          <p className="mt-1 text-sm text-muted">
            You've already applied to this role. Track it from your applications.
          </p>
          <button
            onClick={() => navigate("/applications/me")}
            className="mt-4 rounded-full bg-brand px-6 py-2.5 text-sm font-bold text-white transition hover:bg-brand-dark"
          >
            View my applications
          </button>
        </div>
      );
    }
    return (
      <div>
        <h3 className="text-lg font-bold text-ink">Apply for this role</h3>
        <p className="mt-1 text-sm text-muted">You're signed in as a candidate — one click to apply.</p>
        {error && <div className="mt-3 rounded-lg border border-red-200 bg-red-50 px-4 py-2 text-sm text-red-600">{error}</div>}
        <button
          onClick={apply}
          disabled={submitting}
          className="mt-4 rounded-full bg-brand px-6 py-3 font-bold text-white shadow-md shadow-brand/20 transition hover:bg-brand-dark disabled:opacity-60"
        >
          {submitting ? "Submitting…" : "Apply now"}
        </button>
      </div>
    );
  }

  // --- Not logged in ---------------------------------------------------
  return (
    <div>
      <h3 className="text-lg font-bold text-ink">Apply for this role</h3>
      <p className="mt-1 text-sm text-muted">
        Sign in or create a candidate account to apply — you'll come right back here.
      </p>
      <div className="mt-4 flex flex-col gap-2 sm:flex-row">
        <button
          onClick={() => goAuth("/login")}
          className="rounded-full bg-brand px-6 py-3 font-bold text-white shadow-md shadow-brand/20 transition hover:bg-brand-dark"
        >
          Sign in to apply
        </button>
        <button
          onClick={() => goAuth("/register")}
          className="rounded-full border border-brand px-6 py-3 font-bold text-brand transition hover:bg-brand/5"
        >
          Create candidate account
        </button>
      </div>

      <div className="mt-6 border-t border-gray-100 pt-4">
        {showAnon ? (
          <PublicApplicationForm slug={slug} />
        ) : (
          <button onClick={() => setShowAnon(true)} className="text-sm font-semibold text-brand hover:underline">
            Prefer not to sign up? Apply with just your email →
          </button>
        )}
      </div>
    </div>
  );
}
