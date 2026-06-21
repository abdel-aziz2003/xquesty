/*
 * src/pages/CompanyProfile.jsx
 * ============================
 * MVC ROLE: VIEW (frontend) with inline CONTROLLER effects. The page renders the
 * recruiter's Company Profile inside the shared recruiter DashboardLayout shell
 * (sidebar + top bar), matching the approved Stitch design. Its load effect and
 * create/edit dispatch are Controller logic; persistence is delegated to the
 * companyApi Model.
 *
 * Modes:
 *   GET /company/profile -> 200 => VIEW (header + about + social + completion)
 *                          404  => CREATE (empty form)
 *                          403  => error (non-recruiter)
 *   "Edit company"        => EDIT (prefilled form)
 *
 * The company created here is the entity future job offers will belong to.
 */

import { useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";

import { useAuth } from "../context/AuthContext";
import DashboardLayout from "../components/dashboard/DashboardLayout";
import CompanyProfileForm from "../components/company/CompanyProfileForm";
import {
  Card,
  CompletionCard,
  QuickActionTile,
  SectionHeader,
} from "../components/dashboard/DashboardWidgets";
import { Icon, IconArrowRight } from "../components/dashboard/DashboardIcons";
import {
  createCompany,
  getMyCompany,
  updateCompany,
} from "../services/companyApi";

/** Build the completion checklist from the company record. */
function completion(company) {
  const items = [
    { label: "Add company logo", done: !!company?.logo_url },
    { label: "Add company description", done: !!company?.description },
    { label: "Link official website", done: !!company?.website },
    { label: "Specify company size", done: !!company?.company_size },
    { label: "Add LinkedIn page", done: !!company?.linkedin_url },
  ];
  const done = items.filter((i) => i.done).length;
  return { items, percent: Math.round((done / items.length) * 100) };
}

/** A small icon + text meta chip used in the company header. */
function Chip({ icon, children }) {
  if (!children) return null;
  return (
    <span className="inline-flex items-center gap-1.5 rounded-full bg-surface px-3 py-1 text-sm text-muted">
      <Icon name={icon} className="h-4 w-4 text-brand" />
      {children}
    </span>
  );
}

export default function CompanyProfile() {
  const { user, logout } = useAuth();
  const navigate = useNavigate();

  const [company, setCompany] = useState(null);
  // mode: "loading" | "create" | "view" | "edit" | "error"
  const [mode, setMode] = useState("loading");
  const [loadError, setLoadError] = useState("");

  useEffect(() => {
    let active = true;
    getMyCompany()
      .then((c) => {
        if (!active) return;
        setCompany(c);
        setMode("view");
      })
      .catch((err) => {
        if (!active) return;
        if (err?.response?.status === 404) {
          setMode("create");
        } else if (err?.response?.status === 403) {
          setLoadError("Only recruiter accounts can manage a company profile.");
          setMode("error");
        } else {
          setLoadError("Could not load your company profile. Please try again.");
          setMode("error");
        }
      });
    return () => {
      active = false;
    };
  }, []);

  // CONTROLLER: route the save to create (POST) or update (PUT) by current mode.
  const onSave = async (payload) => {
    const saved =
      mode === "create" ? await createCompany(payload) : await updateCompany(payload);
    setCompany(saved);
    setMode("view");
    return saved;
  };

  const onLogout = async () => {
    await logout();
    navigate("/");
  };

  // CONTROLLER: nav/quick-action routing. "Company" is this page; the recruiter's
  // personal profile stays reachable via Settings; unbuilt destinations log.
  const go = (key) => {
    const routes = {
      dashboard: "/dashboard",
      company: "/company/profile",
      settings: "/recruiter/profile",
    };
    if (routes[key]) navigate(routes[key]);
    else console.log(`navigate -> ${key} (coming in a later sprint)`);
  };

  const nav = [
    { key: "dashboard", label: "Dashboard", icon: "dashboard" },
    { key: "postings", label: "Job Postings", icon: "briefcase" },
    { key: "candidates", label: "Candidates", icon: "candidates" },
    { key: "pipeline", label: "Pipeline", icon: "pipeline" },
    { key: "company", label: "Company", icon: "company", active: true },
    { key: "messages", label: "Messages", icon: "messages" },
    { key: "settings", label: "Settings", icon: "settings" },
  ];
  const mobileNav = [
    { key: "dashboard", label: "Home", icon: "home" },
    { key: "postings", label: "Jobs", icon: "briefcase" },
    { key: "candidates", label: "Candidates", icon: "candidates" },
    { key: "company", label: "Company", icon: "company", active: true },
    { key: "messages", label: "Messages", icon: "messages" },
  ];

  const { items, percent } = completion(company);

  return (
    <DashboardLayout
      title="Company Profile"
      subtitle="Recruiter"
      searchPlaceholder="Search candidates, jobs…"
      nav={nav}
      mobileNav={mobileNav}
      sidebarCta={{ label: "Post a Job", onClick: () => go("postings") }}
      user={{ name: user?.email?.split("@")[0] || "Recruiter", roleLabel: "Recruiter" }}
      onNavigate={(item) => go(item.key)}
      onLogout={onLogout}
    >
      {mode === "loading" && <p className="text-muted">Loading your company…</p>}

      {mode === "error" && (
        <div className="rounded-lg border border-red-200 bg-red-50 px-4 py-3 text-sm text-red-600">
          {loadError}
        </div>
      )}

      {/* CREATE / EDIT — the form */}
      {(mode === "create" || mode === "edit") && (
        <div className="max-w-3xl">
          <h1 className="text-2xl font-black text-ink">
            {mode === "create" ? "Create your company profile" : "Edit company profile"}
          </h1>
          <p className="mt-1 text-muted">
            {mode === "create"
              ? "Tell candidates about your company. Future job offers will belong to it."
              : "Keep your company information up to date."}
          </p>
          <Card className="mt-6 p-6 sm:p-8">
            <CompanyProfileForm
              key={mode}
              initial={company}
              onSave={onSave}
              mode={mode === "create" ? "create" : "edit"}
              onCancel={mode === "edit" ? () => setMode("view") : undefined}
            />
          </Card>
        </div>
      )}

      {/* VIEW — the company header + content cards */}
      {mode === "view" && company && (
        <div className="space-y-6 lg:space-y-8">
          {/* Company header */}
          <Card className="flex flex-col gap-5 p-6 sm:flex-row sm:items-center sm:gap-6">
            <CompanyLogo url={company.logo_url} />
            <div className="min-w-0 flex-1">
              <h1 className="text-2xl font-black text-ink">{company.company_name}</h1>
              {company.industry && <p className="text-muted">{company.industry}</p>}
              <div className="mt-3 flex flex-wrap gap-2">
                <Chip icon="globe">{company.website}</Chip>
                <Chip icon="mapPin">{company.location}</Chip>
                <Chip icon="candidates">
                  {company.company_size ? `${company.company_size} employees` : null}
                </Chip>
              </div>
            </div>
            <button
              onClick={() => setMode("edit")}
              className="flex items-center justify-center gap-2 rounded-full bg-brand px-5 py-2.5 font-bold text-white shadow-md shadow-brand/20 transition hover:bg-brand-dark"
            >
              <Icon name="edit" className="h-5 w-5" /> Edit company
            </button>
          </Card>

          <div className="grid grid-cols-1 gap-6 lg:grid-cols-12 lg:gap-8">
            {/* Left: about + social */}
            <div className="space-y-6 lg:col-span-8 lg:space-y-8">
              <Card className="p-6">
                <h2 className="mb-3 text-lg font-bold text-ink">About Company</h2>
                {company.description ? (
                  <p className="whitespace-pre-line text-muted">{company.description}</p>
                ) : (
                  <p className="text-muted">
                    No description yet.{" "}
                    <button onClick={() => setMode("edit")} className="font-semibold text-brand hover:underline">
                      Add one
                    </button>
                    .
                  </p>
                )}
              </Card>

              <Card className="p-6">
                <h2 className="mb-4 text-lg font-bold text-ink">Social Links</h2>
                <div className="grid grid-cols-1 gap-3 sm:grid-cols-2">
                  <SocialLink icon="linkedin" label="LinkedIn" href={company.linkedin_url} />
                  <SocialLink icon="globe" label="Official Website" href={company.website} />
                </div>
              </Card>
            </div>

            {/* Right: completion + quick actions */}
            <div className="space-y-6 lg:col-span-4 lg:space-y-8">
              <CompletionCard
                title="Profile Completion"
                percent={percent}
                items={items}
                ctaLabel="Finish setup"
                onCta={() => setMode("edit")}
              />
              <div>
                <SectionHeader title="Quick Actions" />
                <div className="grid grid-cols-1 gap-4">
                  <QuickActionTile icon="edit" label="Edit Company" hint="Update company details" onClick={() => setMode("edit")} />
                  <QuickActionTile icon="postAdd" label="Post a Job" hint="Launch a new hiring campaign" onClick={() => go("postings")} />
                  <QuickActionTile icon="personSearch" label="View Candidates" hint="Browse the talent pool" onClick={() => go("candidates")} />
                </div>
              </div>
            </div>
          </div>
        </div>
      )}
    </DashboardLayout>
  );
}

/** Company logo tile — shows the logo image, falling back to a building icon
 *  if there is no URL or the image fails to load. */
function CompanyLogo({ url }) {
  const [broken, setBroken] = useState(false);
  return (
    <div className="grid h-20 w-20 flex-shrink-0 place-items-center overflow-hidden rounded-2xl bg-brand/10 text-brand">
      {url && !broken ? (
        <img
          src={url}
          alt=""
          className="h-full w-full object-cover"
          onError={() => setBroken(true)}
        />
      ) : (
        <Icon name="company" className="h-9 w-9" />
      )}
    </div>
  );
}

/** A social/website link button (or a muted "not set" hint). */
function SocialLink({ icon, label, href }) {
  if (!href) {
    return (
      <div className="flex items-center gap-3 rounded-xl border border-dashed border-gray-200 px-4 py-3 text-sm text-muted">
        <Icon name={icon} className="h-5 w-5 text-gray-400" />
        {label} — not set
      </div>
    );
  }
  return (
    <a
      href={href}
      target="_blank"
      rel="noopener noreferrer"
      className="group flex items-center gap-3 rounded-xl border border-gray-100 px-4 py-3 text-sm font-semibold text-ink transition hover:border-brand/30 hover:bg-surface"
    >
      <span className="grid h-9 w-9 place-items-center rounded-lg bg-brand/10 text-brand">
        <Icon name={icon} className="h-5 w-5" />
      </span>
      <span className="min-w-0 flex-1 truncate">{label}</span>
      <IconArrowRight className="h-4 w-4 text-muted transition group-hover:text-brand" />
    </a>
  );
}
