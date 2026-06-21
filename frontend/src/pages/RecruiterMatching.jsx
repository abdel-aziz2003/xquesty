/*
 * src/pages/RecruiterMatching.jsx
 * ===============================
 * MVC ROLE: VIEW (frontend) + inline CONTROLLER. Ranked AI matches for one job
 * (recruiter). Loads scores; "Recalculate" recomputes. Route /jobs/:id/matching.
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
import MatchingScoreCard from "../components/matching/MatchingScoreCard";
import { getJob } from "../services/jobApi";
import { listForJob, recalcForJob } from "../services/matchingApi";

export default function RecruiterMatching() {
  const { id } = useParams();
  const { user } = useAuth();
  const navigate = useNavigate();
  const go = makeGo(navigate);

  const [job, setJob] = useState(null);
  const [scores, setScores] = useState([]);
  const [state, setState] = useState("loading");
  const [recalcing, setRecalcing] = useState(false);

  useEffect(() => {
    let active = true;
    Promise.all([getJob(id), listForJob(id)])
      .then(([j, s]) => active && (setJob(j), setScores(s), setState("ready")))
      .catch(() => active && setState("error"));
    return () => {
      active = false;
    };
  }, [id]);

  const recalc = async () => {
    setRecalcing(true);
    try {
      setScores(await recalcForJob(id));
    } finally {
      setRecalcing(false);
    }
  };

  return (
    <DashboardLayout
      title="AI Matching"
      subtitle="Recruiter"
      searchPlaceholder="Search…"
      nav={recruiterNav("matching")}
      mobileNav={recruiterMobileNav("matching")}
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
          Could not load matches (is this your job?).
        </div>
      )}

      {state === "ready" && (
        <>
          <section className="mb-6 flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between">
            <h1 className="text-2xl font-black text-ink sm:text-3xl">
              AI Matches{job ? ` for ${job.title}` : ""}
            </h1>
            <button
              onClick={recalc}
              disabled={recalcing}
              className="rounded-full bg-brand px-5 py-2.5 font-bold text-white shadow-md shadow-brand/20 transition hover:bg-brand-dark disabled:opacity-60"
            >
              {recalcing ? "Recalculating…" : "Recalculate matches"}
            </button>
          </section>

          {scores.length === 0 ? (
            <Card className="p-10 text-center text-muted">
              No matches yet. Click “Recalculate matches” once candidates have applied.
            </Card>
          ) : (
            <div className="space-y-4">
              {scores.map((m, i) => (
                <MatchingScoreCard
                  key={m.id}
                  match={m}
                  variant="recruiter"
                  top={i === 0}
                />
              ))}
            </div>
          )}
        </>
      )}
    </DashboardLayout>
  );
}
