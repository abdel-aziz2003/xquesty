/*
 * src/components/recruiter/ApplicantMatchCard.jsx
 * ===============================================
 * MVC ROLE: VIEW + inline CONTROLLER (frontend). One applicant row in the
 * recruiter's applicants list: avatar, name, email, headline, location, applied
 * date, status badge, matching score (+ explanation), CV link and a "View
 * profile" button. The status dropdown advances the application; changing it
 * calls back up to the parent which owns the API call.
 */

import { useNavigate } from "react-router-dom";

import { resolveAvatarUrl } from "../../services/recruiterApi";
import { APP_STATUSES, APP_STATUS_BADGE } from "../../utils/applicationFormat";
import { Avatar } from "../dashboard/DashboardWidgets";
import { Icon } from "../dashboard/DashboardIcons";

const API_BASE = import.meta.env.VITE_API_BASE_URL || "http://localhost:8000";

/** Resolve a CV file URL (/files/...) to an absolute, openable URL. */
function cvHref(url) {
  if (!url) return null;
  if (url.startsWith("http")) return url;
  return `${API_BASE}${url}`;
}

/** Relative-time label from an ISO timestamp. */
function ago(iso) {
  if (!iso) return "";
  const diff = (Date.now() - new Date(iso).getTime()) / 1000;
  if (diff < 3600) return `${Math.max(1, Math.round(diff / 60))}m ago`;
  if (diff < 86400) return `${Math.round(diff / 3600)}h ago`;
  return `${Math.round(diff / 86400)}d ago`;
}

/** Score pill tone by band. */
function scoreTone(score) {
  if (score == null) return "bg-gray-100 text-muted";
  if (score >= 75) return "bg-accent/15 text-accent";
  if (score >= 50) return "bg-brand/10 text-brand";
  return "bg-amber-100 text-amber-700";
}

export default function ApplicantMatchCard({ applicant, onStatusChange }) {
  const navigate = useNavigate();
  const a = applicant;
  const name = a.full_name || a.email || (a.candidate_id ? `Candidate #${a.candidate_id}` : "Applicant");
  const cv = cvHref(a.cv_url);

  return (
    <div className="flex flex-col gap-4 p-5 sm:flex-row sm:items-start sm:justify-between">
      {/* Identity */}
      <div className="flex min-w-0 items-start gap-3">
        <Avatar name={name} src={a.avatar_url ? resolveAvatarUrl(a.avatar_url) : undefined} size="h-11 w-11" />
        <div className="min-w-0">
          <div className="flex flex-wrap items-center gap-2">
            <p className="truncate font-bold text-ink">{name}</p>
            {a.source === "public" && (
              <span className="rounded bg-gray-100 px-1.5 py-0.5 text-[10px] font-bold uppercase text-muted">Public</span>
            )}
          </div>
          {a.email && <p className="truncate text-sm text-muted">{a.email}</p>}
          {a.headline && <p className="truncate text-sm text-ink">{a.headline}</p>}
          <p className="mt-0.5 text-xs text-muted">
            {[a.location, `Applied ${ago(a.applied_at)}`].filter(Boolean).join(" · ")}
          </p>
          {a.match_explanation && (
            <p className="mt-1 max-w-md text-xs text-muted">{a.match_explanation}</p>
          )}
        </div>
      </div>

      {/* Score + actions */}
      <div className="flex flex-shrink-0 flex-col items-start gap-2 sm:items-end">
        <div className="flex items-center gap-2">
          <span className={`rounded-full px-2.5 py-1 text-xs font-black ${scoreTone(a.match_score)}`}>
            {a.match_score != null ? `${Math.round(a.match_score)}% match` : "No score"}
          </span>
          <span className={`rounded-full px-2.5 py-0.5 text-[11px] font-bold capitalize ${APP_STATUS_BADGE[a.status]}`}>
            {a.status}
          </span>
        </div>
        <div className="flex flex-wrap items-center gap-2">
          {cv && (
            <a
              href={cv}
              target="_blank"
              rel="noopener noreferrer"
              className="flex items-center gap-1 rounded-lg border border-gray-200 px-3 py-1.5 text-sm font-semibold text-ink transition hover:bg-surface"
            >
              <Icon name="cv" className="h-4 w-4" /> CV
            </a>
          )}
          {a.candidate_id && (
            <button
              onClick={() => navigate(`/recruiter/candidates/${a.candidate_id}`)}
              className="flex items-center gap-1 rounded-lg border border-brand px-3 py-1.5 text-sm font-semibold text-brand transition hover:bg-brand/5"
            >
              <Icon name="person" className="h-4 w-4" /> View profile
            </button>
          )}
          <select
            value={a.status}
            onChange={(e) => onStatusChange?.(a.application_id, e.target.value)}
            className="rounded-lg border border-gray-300 bg-white px-2 py-1.5 text-sm capitalize outline-none focus:border-brand focus:ring-1 focus:ring-brand"
            aria-label="Change application status"
          >
            {APP_STATUSES.map((s) => (
              <option key={s} value={s}>{s}</option>
            ))}
          </select>
        </div>
      </div>
    </div>
  );
}
