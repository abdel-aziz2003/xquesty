/*
 * src/pages/RecruiterDashboard.jsx
 * ================================
 * MVC ROLE: VIEW (frontend) with inline CONTROLLER handlers. Renders the
 * recruiter's professional SaaS dashboard inside the shared DashboardLayout
 * shell. Navigation/quick-action clicks and logout are Controller logic; the
 * pipeline/applications/stats are presentational placeholders for now (live
 * data arrives when the jobs/company modules are built).
 *
 * This is the recruiter's OWN dashboard — the candidate has a separate one
 * (CandidateDashboard.jsx). Reachable via /dashboard, which dispatches by role.
 *
 * Built to match the approved Stitch "Recruiter Dashboard" desktop + mobile
 * designs (screens ee2e4778… desktop / c93f254b… mobile).
 */

import { useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";

import { useAuth } from "../context/AuthContext";
import { getRecruiterDashboard } from "../services/dashboardApi";
import DashboardLayout from "../components/dashboard/DashboardLayout";
import RecruiterProfileDropdown from "../components/dashboard/RecruiterProfileDropdown";
import {
  makeGo,
  recruiterMobileNav,
  recruiterNav,
} from "../components/dashboard/recruiterChrome";
import {
  Avatar,
  Card,
  CompletionCard,
  QuickActionTile,
  SectionHeader,
  StatCard,
} from "../components/dashboard/DashboardWidgets";
import { IconArrowRight, IconMore } from "../components/dashboard/DashboardIcons";

// Stat tiles: metadata (icon/label/tone) + which live field feeds each value.
const STAT_META = [
  { icon: "briefcase", label: "Active Jobs", tone: "brand", key: "active_jobs" },
  { icon: "candidates", label: "Total Applicants", tone: "blue", key: "total_applicants" },
  { icon: "calendar", label: "New Applications", tone: "accent", key: "new_applications" },
  { icon: "award", label: "Positions Filled", tone: "amber", key: "positions_filled" },
];

const PIPELINE_DOTS = ["bg-gray-300", "bg-brand", "bg-accent", "bg-amber-400"];

const STATUS_STYLES = {
  applied: "bg-brand/10 text-brand",
  reviewing: "bg-gray-100 text-muted",
  shortlisted: "bg-accent/15 text-accent",
  accepted: "bg-accent/15 text-accent",
  rejected: "bg-red-50 text-red-600",
};

/** Relative-time label from an ISO timestamp. */
function ago(iso) {
  if (!iso) return "";
  const diff = (Date.now() - new Date(iso).getTime()) / 1000;
  if (diff < 3600) return `${Math.max(1, Math.round(diff / 60))}m ago`;
  if (diff < 86400) return `${Math.round(diff / 3600)}h ago`;
  return `${Math.round(diff / 86400)}d ago`;
}

export default function RecruiterDashboard() {
  const { user } = useAuth();
  const navigate = useNavigate();
  const go = makeGo(navigate);

  // Live dashboard stats (Sprint 11).
  const [dash, setDash] = useState(null);
  useEffect(() => {
    getRecruiterDashboard().then(setDash).catch(() => {});
  }, []);

  const stats = STAT_META.map((m) => ({
    icon: m.icon,
    label: m.label,
    tone: m.tone,
    value: dash?.[m.key] ?? 0,
  }));
  const pipeline =
    dash?.pipeline || [
      { stage: "Applied", count: 0 },
      { stage: "Reviewing", count: 0 },
      { stage: "Shortlisted", count: 0 },
      { stage: "Accepted", count: 0 },
    ];
  const recent = dash?.recent_applications || [];
  const completionItems = [
    { label: "Create company profile", done: !!dash?.has_company },
    { label: "Post a job", done: (dash?.total_jobs || 0) > 0 },
    { label: "Receive applicants", done: (dash?.total_applicants || 0) > 0 },
    { label: "Shortlist a candidate", done: (dash?.shortlisted || 0) > 0 },
  ];
  const completionPct = Math.round(
    (completionItems.filter((i) => i.done).length / completionItems.length) * 100
  );

  return (
    <DashboardLayout
      title="Dashboard"
      subtitle="Recruiter"
      searchPlaceholder="Search candidates, jobs…"
      nav={recruiterNav("dashboard")}
      mobileNav={recruiterMobileNav("dashboard")}
      sidebarCta={{ label: "Post a Job", onClick: () => navigate("/jobs/new") }}
      user={{ name: user?.email?.split("@")[0] || "Recruiter", roleLabel: "Recruiter" }}
      onNavigate={(item) => go(item.key)}
      profileMenu={<RecruiterProfileDropdown />}
    >
      {/* Welcome */}
      <section className="mb-8 flex flex-col gap-4 sm:flex-row sm:items-center sm:justify-between">
        <div>
          <h1 className="text-2xl font-black text-ink sm:text-3xl">
            Welcome back, {user?.email?.split("@")[0] || "there"} 👋
          </h1>
          <p className="mt-1 text-muted">Here's what's happening with your hiring pipeline today.</p>
        </div>
        <button
          onClick={() => navigate("/jobs/new")}
          className="flex items-center justify-center gap-2 rounded-full bg-brand px-6 py-3 font-bold text-white shadow-md shadow-brand/20 transition hover:bg-brand-dark"
        >
          Post a new job
        </button>
      </section>

      {/* Active jobs stats */}
      <section className="mb-8 grid grid-cols-2 gap-4 lg:grid-cols-4 lg:gap-6">
        {stats.map((s) => (
          <StatCard key={s.label} {...s} />
        ))}
      </section>

      {/* Two-column: left (pipeline + company completion) / right (recent apps) */}
      <section className="mb-8 grid grid-cols-1 gap-6 lg:grid-cols-12 lg:gap-8">
        <div className="space-y-6 lg:col-span-8 lg:space-y-8">
          {/* Candidate pipeline preview */}
          <Card className="overflow-hidden p-6">
            <SectionHeader
              title="Candidate Pipeline"
              action={
                <button onClick={() => go("pipeline")} className="flex items-center gap-1 text-sm font-bold text-brand hover:underline">
                  View Pipeline <IconArrowRight className="h-4 w-4" />
                </button>
              }
            />
            <div className="flex gap-4 overflow-x-auto pb-2">
              {pipeline.map((col, i) => {
                const people = recent.filter(
                  (r) => r.status === col.stage.toLowerCase()
                );
                return (
                  <div key={col.stage} className="min-w-[200px] flex-1">
                    <div className="mb-3 flex items-center justify-between px-1">
                      <span className="text-xs font-bold uppercase tracking-wide text-muted">
                        {col.stage} ({col.count})
                      </span>
                      <span className={`h-1.5 w-1.5 rounded-full ${PIPELINE_DOTS[i] || "bg-gray-300"}`} />
                    </div>
                    <div className="space-y-3">
                      {people.length === 0 && (
                        <div className="rounded-xl border border-dashed border-gray-200 p-4 text-center text-[11px] text-muted">
                          No candidates
                        </div>
                      )}
                      {people.slice(0, 3).map((p) => (
                        <div key={p.id} className="cursor-pointer rounded-xl border border-gray-100 bg-surface p-4 transition-all hover:border-brand/30">
                          <p className="truncate text-sm font-bold text-ink">{p.applicant || "Applicant"}</p>
                          <p className="mb-3 truncate text-[11px] text-muted">{p.role}</p>
                          <div className="flex items-center justify-end">
                            <span className="grid h-6 w-6 place-items-center rounded-full bg-brand/10 text-brand">
                              <IconMore className="h-4 w-4" />
                            </span>
                          </div>
                        </div>
                      ))}
                    </div>
                  </div>
                );
              })}
            </div>
          </Card>

          {/* Company / profile completion */}
          <CompletionCard
            title="Company Profile Completion"
            percent={completionPct}
            items={completionItems}
            ctaLabel="Complete company profile"
            onCta={() => go("company")}
          />
        </div>

        {/* Recent applications */}
        <div className="lg:col-span-4">
          <Card className="flex h-full flex-col overflow-hidden">
            <div className="flex items-center justify-between border-b border-gray-100 p-5">
              <h2 className="text-lg font-bold text-ink">Recent Applications</h2>
              <span className="rounded-md bg-brand/10 px-2 py-1 text-[10px] font-bold text-brand">
                New: {dash?.new_applications ?? 0}
              </span>
            </div>
            <div className="flex-1 divide-y divide-gray-100">
              {recent.length === 0 && (
                <p className="p-6 text-center text-sm text-muted">No applications yet.</p>
              )}
              {recent.map((a) => (
                <button
                  key={a.id}
                  onClick={() => go("candidates")}
                  className="group block w-full p-4 text-left transition-colors hover:bg-surface"
                >
                  <div className="flex items-center gap-3">
                    <Avatar name={a.applicant || "?"} size="h-9 w-9" />
                    <div className="min-w-0 flex-1">
                      <div className="flex items-center justify-between">
                        <span className="truncate text-sm font-bold text-ink group-hover:text-brand">{a.applicant || "Applicant"}</span>
                        <span className="ml-2 flex-shrink-0 text-[10px] font-medium text-muted">{ago(a.created_at)}</span>
                      </div>
                      <p className="truncate text-[11px] text-muted">{a.role}</p>
                    </div>
                  </div>
                  <div className="mt-2 flex items-center justify-between pl-12">
                    <span className={`rounded px-2 py-0.5 text-[9px] font-black uppercase ${STATUS_STYLES[a.status] || "bg-gray-100 text-muted"}`}>
                      {a.status}
                    </span>
                  </div>
                </button>
              ))}
            </div>
            <button
              onClick={() => go("candidates")}
              className="border-t border-gray-100 p-4 text-center text-sm font-bold text-brand transition-colors hover:bg-brand/5"
            >
              View all applicants
            </button>
          </Card>
        </div>
      </section>

      {/* Quick actions */}
      <section>
        <SectionHeader title="Quick Actions" />
        <div className="grid grid-cols-1 gap-4 md:grid-cols-3 lg:gap-6">
          <QuickActionTile variant="primary" icon="postAdd" label="Create Job" hint="Launch a new hiring campaign" onClick={() => navigate("/jobs/new")} />
          <QuickActionTile icon="personSearch" label="View Candidates" hint="Browse the entire talent pool" onClick={() => go("candidates")} />
          <QuickActionTile icon="company" label="Manage Company" hint="Edit profile and team settings" onClick={() => go("company")} />
        </div>
      </section>
    </DashboardLayout>
  );
}
