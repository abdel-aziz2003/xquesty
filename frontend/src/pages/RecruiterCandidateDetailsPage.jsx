/*
 * src/pages/RecruiterCandidateDetailsPage.jsx
 * ===========================================
 * MVC ROLE: VIEW + inline CONTROLLER (frontend). The recruiter's view of a
 * candidate who applied to one of their jobs (/recruiter/candidates/:id). Loads
 * GET /recruiter/candidates/{id} — which the backend gates to candidates who
 * applied to one of THIS recruiter's jobs (403 otherwise) — and renders the
 * profile, skills, experience, CV link and the application history with the
 * matching score for each of the recruiter's jobs. Opened from the applicants
 * list ("View profile").
 */

import { useEffect, useState } from "react";
import { useNavigate, useParams } from "react-router-dom";

import { useAuth } from "../context/AuthContext";
import DashboardLayout from "../components/dashboard/DashboardLayout";
import RecruiterProfileDropdown from "../components/dashboard/RecruiterProfileDropdown";
import { Avatar, Card } from "../components/dashboard/DashboardWidgets";
import { recruiterMobileNav, recruiterNav, makeGo } from "../components/dashboard/recruiterChrome";
import { getCandidateDetails, resolveAvatarUrl } from "../services/recruiterApi";
import { APP_STATUS_BADGE } from "../utils/applicationFormat";

const API_BASE = import.meta.env.VITE_API_BASE_URL || "http://localhost:8000";

function cvHref(url) {
  if (!url) return null;
  return url.startsWith("http") ? url : `${API_BASE}${url}`;
}

/** Render one experience entry (parsed CV data may be a string or an object). */
function expText(item) {
  if (item == null) return "";
  if (typeof item === "string") return item;
  if (typeof item === "object") {
    return [item.title, item.company, item.years || item.duration]
      .filter(Boolean)
      .join(" · ") || JSON.stringify(item);
  }
  return String(item);
}

export default function RecruiterCandidateDetailsPage() {
  const { id } = useParams();
  const { user } = useAuth();
  const navigate = useNavigate();
  const go = makeGo(navigate);

  const [data, setData] = useState(null);
  const [state, setState] = useState("loading"); // loading | ready | forbidden | error

  useEffect(() => {
    let active = true;
    getCandidateDetails(id)
      .then((d) => active && (setData(d), setState("ready")))
      .catch((err) => {
        if (!active) return;
        setState(err?.response?.status === 403 ? "forbidden" : "error");
      });
    return () => {
      active = false;
    };
  }, [id]);

  const cv = cvHref(data?.cv_url);

  return (
    <DashboardLayout
      title="Candidate"
      subtitle="Recruiter"
      searchPlaceholder="Search candidates…"
      nav={recruiterNav("candidates")}
      mobileNav={recruiterMobileNav("candidates")}
      sidebarCta={{ label: "Post a Job", onClick: () => navigate("/jobs/new") }}
      user={{ name: user?.email?.split("@")[0] || "Recruiter", roleLabel: "Recruiter" }}
      onNavigate={(item) => go(item.key)}
      profileMenu={<RecruiterProfileDropdown />}
    >
      <button onClick={() => navigate(-1)} className="mb-4 text-sm font-semibold text-brand hover:underline">
        ← Back
      </button>

      {state === "loading" && <p className="text-muted">Loading…</p>}
      {state === "forbidden" && (
        <div className="rounded-lg border border-amber-200 bg-amber-50 px-4 py-3 text-sm text-amber-700">
          You can only view candidates who applied to one of your jobs.
        </div>
      )}
      {state === "error" && (
        <div className="rounded-lg border border-red-200 bg-red-50 px-4 py-3 text-sm text-red-600">
          Could not load this candidate.
        </div>
      )}

      {state === "ready" && data && (
        <div className="space-y-6 lg:space-y-8">
          {/* Header */}
          <Card className="flex flex-col gap-4 p-6 sm:flex-row sm:items-center">
            <Avatar name={data.full_name || data.email || "Candidate"} src={resolveAvatarUrl(data.avatar_url)} size="h-16 w-16" />
            <div className="min-w-0">
              <h1 className="text-2xl font-black text-ink">{data.full_name || `Candidate #${data.candidate_id}`}</h1>
              {data.headline && <p className="text-muted">{data.headline}</p>}
              <p className="mt-1 text-sm text-muted">
                {[data.email, data.location, data.phone].filter(Boolean).join(" · ")}
              </p>
            </div>
            {cv && (
              <a
                href={cv}
                target="_blank"
                rel="noopener noreferrer"
                className="ml-auto rounded-lg bg-brand px-4 py-2 text-sm font-bold text-white transition hover:bg-brand-dark"
              >
                View CV
              </a>
            )}
          </Card>

          <div className="grid grid-cols-1 gap-6 lg:grid-cols-12 lg:gap-8">
            <div className="space-y-6 lg:col-span-8 lg:space-y-8">
              {data.bio && (
                <Card className="p-6">
                  <h2 className="mb-3 text-lg font-bold text-ink">About</h2>
                  <p className="whitespace-pre-line text-muted">{data.bio}</p>
                </Card>
              )}

              <Card className="p-6">
                <h2 className="mb-3 text-lg font-bold text-ink">Skills</h2>
                {data.skills?.length ? (
                  <div className="flex flex-wrap gap-2">
                    {data.skills.map((s) => (
                      <span key={s} className="rounded-full bg-brand/10 px-3 py-1 text-sm font-medium text-brand">{s}</span>
                    ))}
                  </div>
                ) : (
                  <p className="text-muted">No skills parsed from the CV yet.</p>
                )}
              </Card>

              <Card className="p-6">
                <h2 className="mb-3 text-lg font-bold text-ink">Experience</h2>
                {data.experience?.length ? (
                  <ul className="space-y-2">
                    {data.experience.map((item, i) => (
                      <li key={i} className="rounded-xl border border-gray-100 bg-surface px-4 py-2.5 text-sm text-ink">
                        {expText(item)}
                      </li>
                    ))}
                  </ul>
                ) : (
                  <p className="text-muted">No experience parsed from the CV yet.</p>
                )}
              </Card>
            </div>

            {/* Applications to this recruiter's jobs + match scores */}
            <div className="lg:col-span-4">
              <Card className="p-6">
                <h2 className="mb-4 text-lg font-bold text-ink">Applications to your jobs</h2>
                <div className="space-y-3">
                  {data.applications?.map((a) => (
                    <button
                      key={a.application_id}
                      onClick={() => navigate(`/jobs/${a.job_id}`)}
                      className="block w-full rounded-xl border border-gray-100 p-4 text-left transition hover:border-brand/30 hover:bg-surface"
                    >
                      <div className="flex items-center justify-between gap-2">
                        <span className="truncate font-bold text-ink">{a.job_title}</span>
                        <span className={`rounded-full px-2 py-0.5 text-[10px] font-bold capitalize ${APP_STATUS_BADGE[a.status]}`}>
                          {a.status}
                        </span>
                      </div>
                      {a.match_score != null && (
                        <p className="mt-1 text-sm font-semibold text-brand">{Math.round(a.match_score)}% match</p>
                      )}
                      {a.match_explanation && <p className="mt-1 text-xs text-muted">{a.match_explanation}</p>}
                    </button>
                  ))}
                </div>
              </Card>
            </div>
          </div>
        </div>
      )}
    </DashboardLayout>
  );
}
