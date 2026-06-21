/*
 * src/pages/InterviewList.jsx
 * ===========================
 * MVC ROLE: VIEW (frontend) + inline CONTROLLER. Role-aware interviews list:
 * recruiters see interviews across their jobs (and can manage them); candidates
 * see their own. Route /interviews.
 */

import { useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";

import { useAuth } from "../context/AuthContext";
import DashboardLayout from "../components/dashboard/DashboardLayout";
import CandidateProfileDropdown from "../components/dashboard/CandidateProfileDropdown";
import RecruiterProfileDropdown from "../components/dashboard/RecruiterProfileDropdown";
import { Card } from "../components/dashboard/DashboardWidgets";
import {
  makeGo as recruiterGo,
  recruiterMobileNav,
  recruiterNav,
} from "../components/dashboard/recruiterChrome";
import {
  candidateMobileNav,
  candidateNav,
  makeGo as candidateGo,
} from "../components/dashboard/candidateChrome";
import InterviewCard from "../components/interview/InterviewCard";
import { listMyInterviews, updateInterview } from "../services/interviewApi";

const FILTERS = ["all", "scheduled", "completed", "cancelled"];

export default function InterviewList() {
  const { user, logout } = useAuth();
  const navigate = useNavigate();
  const isRecruiter = user?.role === "recruiter";
  const go = (isRecruiter ? recruiterGo : candidateGo)(navigate);

  const [items, setItems] = useState([]);
  const [filter, setFilter] = useState("all");
  const [state, setState] = useState("loading");

  const load = () =>
    listMyInterviews()
      .then((d) => (setItems(d), setState("ready")))
      .catch(() => setState("error"));

  useEffect(() => {
    load();
  }, []);

  const onLogout = async () => {
    await logout();
    navigate("/");
  };

  const onComplete = async (iv) => {
    await updateInterview(iv.id, { status: "completed" });
    load();
  };
  const onReschedule = async (iv) => {
    const v = window.prompt("New date & time (YYYY-MM-DDTHH:MM):", "");
    if (!v) return;
    await updateInterview(iv.id, { scheduled_at: `${v}:00` });
    load();
  };

  const shown = filter === "all" ? items : items.filter((i) => i.status === filter);

  return (
    <DashboardLayout
      title="Interviews"
      subtitle={isRecruiter ? "Recruiter" : "Candidate"}
      searchPlaceholder="Search interviews…"
      nav={isRecruiter ? recruiterNav("interviews") : candidateNav("interviews")}
      mobileNav={isRecruiter ? recruiterMobileNav("interviews") : candidateMobileNav("interviews")}
      sidebarCta={isRecruiter ? { label: "Post a Job", onClick: () => navigate("/jobs/new") } : undefined}
      user={{ name: user?.email?.split("@")[0] || "User", roleLabel: isRecruiter ? "Recruiter" : "Candidate" }}
      onNavigate={(item) => go(item.key)}
      onLogout={onLogout}
      profileMenu={isRecruiter ? <RecruiterProfileDropdown /> : <CandidateProfileDropdown />}
    >
      <section className="mb-6">
        <h1 className="text-2xl font-black text-ink sm:text-3xl">Interviews</h1>
        <p className="mt-1 text-muted">Your scheduled interviews.</p>
      </section>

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

      {state === "loading" && <p className="text-muted">Loading…</p>}
      {state === "error" && (
        <div className="rounded-lg border border-red-200 bg-red-50 px-4 py-3 text-sm text-red-600">
          Could not load interviews.
        </div>
      )}
      {state === "ready" && shown.length === 0 && (
        <Card className="p-10 text-center text-muted">No interviews here yet.</Card>
      )}

      <div className="space-y-4">
        {shown.map((iv) => (
          <InterviewCard
            key={iv.id}
            interview={iv}
            canManage={isRecruiter}
            onComplete={onComplete}
            onReschedule={onReschedule}
          />
        ))}
      </div>
    </DashboardLayout>
  );
}
