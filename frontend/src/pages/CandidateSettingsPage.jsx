/*
 * src/pages/CandidateSettingsPage.jsx
 * ===================================
 * MVC ROLE: VIEW + inline CONTROLLER (frontend). The candidate settings page,
 * reachable from the profile dropdown (/candidate/settings). It loads the
 * combined account+profile (GET /candidate/me) once and hosts three tab
 * sections — My Profile, Account, Security — each its own component. Built to
 * match the approved Stitch "Candidate Settings" design.
 */

import { useEffect, useState } from "react";
import { useNavigate, useSearchParams } from "react-router-dom";

import { useAuth } from "../context/AuthContext";
import DashboardLayout from "../components/dashboard/DashboardLayout";
import CandidateProfileDropdown from "../components/dashboard/CandidateProfileDropdown";
import { Card } from "../components/dashboard/DashboardWidgets";
import { candidateMobileNav, candidateNav, makeGo } from "../components/dashboard/candidateChrome";
import CandidateProfileSettings from "../components/candidate/CandidateProfileSettings";
import CandidateAccountSettings from "../components/candidate/CandidateAccountSettings";
import CandidateSecuritySettings from "../components/candidate/CandidateSecuritySettings";
import { getMe } from "../services/candidateApi";

const TABS = [
  { key: "profile", label: "My Profile" },
  { key: "account", label: "Account" },
  { key: "security", label: "Security" },
];

export default function CandidateSettingsPage() {
  const { user } = useAuth();
  const navigate = useNavigate();
  const go = makeGo(navigate);
  const [params, setParams] = useSearchParams();
  const tab = TABS.some((t) => t.key === params.get("tab")) ? params.get("tab") : "profile";

  const [me, setMe] = useState(null);
  const [state, setState] = useState("loading"); // loading | ready | error

  const load = () => {
    getMe()
      .then((d) => (setMe(d), setState("ready")))
      .catch(() => setState("error"));
  };
  useEffect(load, []);

  const setTab = (key) => setParams(key === "profile" ? {} : { tab: key });

  return (
    <DashboardLayout
      title="Settings"
      subtitle="Candidate"
      searchPlaceholder="Search…"
      nav={candidateNav(null)}
      mobileNav={candidateMobileNav(null)}
      user={{ name: me?.full_name || user?.email?.split("@")[0] || "Candidate", roleLabel: "Candidate" }}
      onNavigate={(item) => go(item.key)}
      profileMenu={<CandidateProfileDropdown />}
    >
      <section className="mb-6">
        <h1 className="text-2xl font-black text-ink sm:text-3xl">Settings</h1>
        <p className="mt-1 text-muted">Manage your profile, account and security.</p>
      </section>

      {state === "loading" && <p className="text-muted">Loading…</p>}
      {state === "error" && (
        <div className="rounded-lg border border-red-200 bg-red-50 px-4 py-3 text-sm text-red-600">
          Could not load your settings.
        </div>
      )}

      {state === "ready" && (
        <div className="grid grid-cols-1 gap-6 lg:grid-cols-12 lg:gap-8">
          {/* Vertical tab list */}
          <aside className="lg:col-span-3">
            <nav className="flex gap-2 overflow-x-auto lg:flex-col lg:gap-1">
              {TABS.map((t) => (
                <button
                  key={t.key}
                  onClick={() => setTab(t.key)}
                  className={`whitespace-nowrap rounded-xl px-4 py-2.5 text-left text-sm font-semibold transition ${
                    tab === t.key ? "bg-brand/10 text-brand" : "text-muted hover:bg-surface hover:text-brand"
                  }`}
                >
                  {t.label}
                </button>
              ))}
            </nav>
          </aside>

          {/* Active tab panel */}
          <div className="lg:col-span-9">
            <Card className="p-6 sm:p-8">
              {tab === "profile" && <CandidateProfileSettings me={me} onRefresh={load} />}
              {tab === "account" && <CandidateAccountSettings me={me} onRefresh={load} />}
              {tab === "security" && <CandidateSecuritySettings />}
            </Card>
          </div>
        </div>
      )}
    </DashboardLayout>
  );
}
