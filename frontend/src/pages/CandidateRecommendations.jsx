/*
 * src/pages/CandidateRecommendations.jsx
 * ======================================
 * MVC ROLE: VIEW (frontend) + inline CONTROLLER. AI-matched jobs ranked for the
 * candidate. Loads from matchingApi; View/Apply navigate. Route /recommendations.
 */

import { useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";

import { useAuth } from "../context/AuthContext";
import DashboardLayout from "../components/dashboard/DashboardLayout";
import { Card } from "../components/dashboard/DashboardWidgets";
import {
  candidateMobileNav,
  candidateNav,
  makeGo,
} from "../components/dashboard/candidateChrome";
import MatchingScoreCard from "../components/matching/MatchingScoreCard";
import { listForCandidate } from "../services/matchingApi";

export default function CandidateRecommendations() {
  const { user, logout } = useAuth();
  const navigate = useNavigate();
  const go = makeGo(navigate);

  const [matches, setMatches] = useState([]);
  const [state, setState] = useState("loading");

  useEffect(() => {
    let active = true;
    listForCandidate()
      .then((d) => active && (setMatches(d), setState("ready")))
      .catch(() => active && setState("error"));
    return () => {
      active = false;
    };
  }, []);

  const onLogout = async () => {
    await logout();
    navigate("/");
  };

  return (
    <DashboardLayout
      title="Recommended for you"
      subtitle="Candidate"
      searchPlaceholder="Search jobs…"
      nav={candidateNav("jobs")}
      mobileNav={candidateMobileNav("jobs")}
      user={{ name: user?.email?.split("@")[0] || "Candidate", roleLabel: "Candidate" }}
      onNavigate={(item) => go(item.key)}
      onLogout={onLogout}
    >
      <section className="mb-6">
        <h1 className="text-2xl font-black text-ink sm:text-3xl">Recommended for you</h1>
        <p className="mt-1 text-muted">Jobs matched to your CV and skills.</p>
      </section>

      {state === "loading" && <p className="text-muted">Loading…</p>}
      {state === "error" && (
        <div className="rounded-lg border border-red-200 bg-red-50 px-4 py-3 text-sm text-red-600">
          Could not load recommendations.
        </div>
      )}
      {state === "ready" && matches.length === 0 && (
        <Card className="p-10 text-center text-muted">
          No recommendations yet. Upload a CV and apply to jobs — matches appear once a
          recruiter runs matching.
        </Card>
      )}

      <div className="space-y-4">
        {matches.map((m, i) => (
          <MatchingScoreCard
            key={m.id}
            match={m}
            variant="candidate"
            top={i === 0}
            onView={(jid) => navigate(`/jobs/${jid}`)}
            onApply={(jid) => navigate(`/jobs/${jid}/apply`)}
          />
        ))}
      </div>
    </DashboardLayout>
  );
}
