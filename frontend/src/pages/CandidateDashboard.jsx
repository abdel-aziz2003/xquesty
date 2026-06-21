/*
 * src/pages/CandidateDashboard.jsx
 * ================================
 * MVC ROLE: VIEW (frontend) with inline CONTROLLER handlers. Renders the
 * candidate's professional SaaS dashboard inside the shared DashboardLayout
 * shell. Navigation/quick-action clicks and logout are Controller logic; the
 * displayed metrics/jobs/activity are presentational placeholders for now
 * (live data arrives when the jobs/applications modules are built).
 *
 * This is the candidate's OWN dashboard — the recruiter has a separate one
 * (RecruiterDashboard.jsx). Reachable via /dashboard, which dispatches by role.
 *
 * Built to match the approved Stitch "Candidate Dashboard" desktop + mobile
 * designs (screens 03455b59… desktop / 578fc507… mobile).
 */

import { useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";

import { useAuth } from "../context/AuthContext";
import DashboardLayout from "../components/dashboard/DashboardLayout";
import CandidateProfileDropdown from "../components/dashboard/CandidateProfileDropdown";
import {
  Card,
  CompletionCard,
  QuickActionTile,
  SectionHeader,
  StatCard,
} from "../components/dashboard/DashboardWidgets";
import { Icon } from "../components/dashboard/DashboardIcons";
import { candidateMobileNav, candidateNav, makeGo } from "../components/dashboard/candidateChrome";
import { getCandidateDashboard } from "../services/dashboardApi";

// Stat tiles: metadata + which live field feeds each value.
const STAT_META = [
  { icon: "applications", label: "Applications", tone: "brand", key: "total_applications" },
  { icon: "eye", label: "In Review", tone: "blue", key: "in_review" },
  { icon: "calendar", label: "Interviews", tone: "accent", key: "interviews" },
  { icon: "award", label: "Offers", tone: "amber", key: "offers" },
];

const APP_STATUS_TONE = {
  applied: "brand",
  reviewing: "blue",
  shortlisted: "accent",
  accepted: "accent",
  rejected: "muted",
};

/** Relative-time label from an ISO timestamp. */
function ago(iso) {
  if (!iso) return "";
  const diff = (Date.now() - new Date(iso).getTime()) / 1000;
  if (diff < 3600) return `${Math.max(1, Math.round(diff / 60))}m ago`;
  if (diff < 86400) return `${Math.round(diff / 3600)}h ago`;
  return `${Math.round(diff / 86400)}d ago`;
}

export default function CandidateDashboard() {
  const { user } = useAuth();
  const navigate = useNavigate();
  // Shared candidate nav/route map (sidebar focuses on core work; profile,
  // settings and logout live in the top-right profile dropdown — Sprint 12).
  const go = makeGo(navigate);

  // Live dashboard stats (Sprint 12).
  const [dash, setDash] = useState(null);
  useEffect(() => {
    getCandidateDashboard().then(setDash).catch(() => {});
  }, []);

  const stats = STAT_META.map((m) => ({
    icon: m.icon, label: m.label, tone: m.tone, value: dash?.[m.key] ?? 0,
  }));
  const completionItems = [
    { label: "Complete your profile", done: !!dash?.profile_complete },
    { label: "Upload a CV", done: (dash?.cv_count || 0) > 0 },
    { label: "Apply to a job", done: (dash?.total_applications || 0) > 0 },
    { label: "Get AI recommendations", done: (dash?.recommendation_count || 0) > 0 },
  ];
  const completionPct = Math.round(
    (completionItems.filter((i) => i.done).length / completionItems.length) * 100
  );
  const recent = dash?.recent_applications || [];

  const toneText = {
    accent: "bg-accent/15 text-accent",
    blue: "bg-blue-50 text-blue-600",
    brand: "bg-brand/10 text-brand",
    muted: "bg-gray-100 text-muted",
  };

  return (
    <DashboardLayout
      title="Dashboard"
      subtitle="Candidate"
      searchPlaceholder="Search for jobs, skills, or companies…"
      nav={candidateNav("dashboard")}
      mobileNav={candidateMobileNav("dashboard")}
      user={{ name: user?.email?.split("@")[0] || "Candidate", roleLabel: "Candidate · Free plan" }}
      onNavigate={(item) => go(item.key)}
      profileMenu={<CandidateProfileDropdown />}
    >
      {/* Welcome */}
      <section className="mb-8 flex flex-col gap-4 sm:flex-row sm:items-end sm:justify-between">
        <div>
          <h1 className="text-2xl font-black text-ink sm:text-3xl">
            Welcome back, {user?.email?.split("@")[0] || "there"} 👋
          </h1>
          <p className="mt-1 text-muted">Your applications are performing 15% better this week.</p>
        </div>
        <button
          onClick={() => go("profile")}
          className="flex items-center justify-center gap-2 rounded-full bg-brand px-6 py-2.5 font-bold text-white shadow-md shadow-brand/20 transition hover:bg-brand-dark"
        >
          <Icon name="person" className="h-5 w-5" /> Complete your profile
        </button>
      </section>

      {/* Status / stat cards */}
      <section className="mb-8 grid grid-cols-2 gap-4 lg:grid-cols-4 lg:gap-6">
        {stats.map((s) => (
          <StatCard key={s.label} {...s} />
        ))}
      </section>

      {/* Two-column: left (completion + jobs) / right (activity + upsell) */}
      <section className="mb-8 grid grid-cols-1 gap-6 lg:grid-cols-12 lg:gap-8">
        <div className="space-y-6 lg:col-span-8 lg:space-y-8">
          <CompletionCard
            title="Complete your profile"
            percent={completionPct}
            items={completionItems}
            ctaLabel="Finish setup"
            onCta={() => go("profile")}
          />

          <div>
            <SectionHeader
              title="Recommended for you"
              action={
                <button onClick={() => go("jobs")} className="text-sm font-semibold text-brand hover:underline">
                  View all
                </button>
              }
            />
            <Card className="flex items-center gap-4 p-5 transition-all hover:border-brand/30">
              <span className="grid h-12 w-12 flex-shrink-0 place-items-center rounded-xl bg-brand/10 text-brand">
                <Icon name="skills" className="h-6 w-6" />
              </span>
              <div className="min-w-0 flex-1">
                <h3 className="font-bold text-ink">
                  {dash?.recommendation_count
                    ? `${dash.recommendation_count} AI-matched job${dash.recommendation_count === 1 ? "" : "s"} for you`
                    : "Get AI-matched jobs"}
                </h3>
                <p className="text-sm text-muted">
                  {dash?.top_match_score != null
                    ? `Top match ${Math.round(dash.top_match_score)}% · based on your CV & skills.`
                    : "Upload a CV and apply — recommendations appear here."}
                </p>
              </div>
              <button
                onClick={() => go("jobs")}
                className="flex-shrink-0 rounded-full bg-brand px-5 py-2 text-sm font-bold text-white transition hover:bg-brand-dark"
              >
                View
              </button>
            </Card>
          </div>
        </div>

        <div className="space-y-6 lg:col-span-4 lg:space-y-8">
          {/* Recent activity */}
          <Card className="p-6">
            <h2 className="mb-6 text-lg font-bold text-ink">Recent Activity</h2>
            <div className="relative space-y-6">
              <div className="absolute bottom-2 left-3 top-2 w-px bg-gray-100" />
              {recent.length === 0 && (
                <p className="text-sm text-muted">No activity yet — apply to a job to get started.</p>
              )}
              {recent.map((a) => (
                <div key={a.id} className="relative flex items-start gap-4">
                  <span className={`z-10 grid h-6 w-6 flex-shrink-0 place-items-center rounded-full ${toneText[APP_STATUS_TONE[a.status] || "muted"]}`}>
                    <Icon name="applications" className="h-3.5 w-3.5" />
                  </span>
                  <div className="flex-1">
                    <p className="text-sm font-semibold capitalize text-ink">Application {a.status}</p>
                    <p className="text-sm text-muted">{a.role || "Job"}</p>
                    <p className="mt-1 text-xs text-gray-400">{ago(a.created_at)}</p>
                  </div>
                </div>
              ))}
            </div>
          </Card>

          {/* Upsell */}
          <div className="relative overflow-hidden rounded-2xl bg-brand p-6 text-white">
            <h3 className="mb-2 text-lg font-bold">Go Premium</h3>
            <p className="mb-6 text-sm text-white/90">Get 3x more profile views and priority support.</p>
            <button className="w-full rounded-full bg-white py-3 font-bold text-brand transition hover:bg-white/90">
              Upgrade Now
            </button>
            <div className="pointer-events-none absolute -bottom-4 -right-4 h-24 w-24 rounded-full bg-white/10" />
          </div>
        </div>
      </section>

      {/* CV / profile quick actions */}
      <section>
        <SectionHeader title="Quick Actions" />
        <div className="grid grid-cols-2 gap-4 lg:grid-cols-4 lg:gap-6">
          <QuickActionTile icon="upload" label="Upload CV" onClick={() => go("cv")} />
          <QuickActionTile icon="edit" label="Edit Profile" onClick={() => go("profile")} />
          <QuickActionTile icon="briefcase" label="Browse Jobs" onClick={() => go("jobs")} />
          <QuickActionTile icon="skills" label="Update Skills" onClick={() => go("profile")} />
        </div>
      </section>
    </DashboardLayout>
  );
}
