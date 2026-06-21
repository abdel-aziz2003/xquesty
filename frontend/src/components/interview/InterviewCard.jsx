/*
 * src/components/interview/InterviewCard.jsx
 * ==========================================
 * MVC ROLE: VIEW (frontend, presentational). One interview: candidate + role,
 * date/time, mode, location/link, status badge, and (recruiter) actions.
 */

import { Card } from "../dashboard/DashboardWidgets";
import { Icon } from "../dashboard/DashboardIcons";

const STATUS_BADGE = {
  scheduled: "bg-brand/10 text-brand",
  completed: "bg-accent/15 text-accent",
  cancelled: "bg-red-50 text-red-600",
};

const MODE_LABEL = { remote: "Remote", onsite: "On-site", phone: "Phone" };

function when(iso) {
  if (!iso) return "";
  try {
    return new Date(iso).toLocaleString(undefined, {
      weekday: "short", month: "short", day: "numeric", hour: "numeric", minute: "2-digit",
    });
  } catch {
    return iso;
  }
}

export default function InterviewCard({ interview, canManage = false, onReschedule, onComplete }) {
  const iv = interview;
  return (
    <Card className="p-5">
      <div className="flex flex-col gap-3 sm:flex-row sm:items-start sm:justify-between">
        <div className="min-w-0">
          <div className="flex items-center gap-3">
            <h3 className="truncate text-lg font-bold text-ink">{iv.candidate_label || "Candidate"}</h3>
            <span className={`rounded-full px-2.5 py-0.5 text-[11px] font-bold capitalize ${STATUS_BADGE[iv.status] || "bg-gray-100 text-muted"}`}>
              {iv.status}
            </span>
          </div>
          <p className="text-sm text-muted">{iv.job_title || "Role"}</p>
          <div className="mt-3 flex flex-wrap items-center gap-3 text-sm text-ink">
            <span className="inline-flex items-center gap-1.5">
              <Icon name="calendar" className="h-4 w-4 text-brand" /> {when(iv.scheduled_at)}
            </span>
            {iv.mode && (
              <span className="rounded-full bg-surface px-3 py-1 text-xs text-muted">
                {MODE_LABEL[iv.mode] || iv.mode}
              </span>
            )}
          </div>
          {iv.location_or_link && (
            <p className="mt-2 break-all text-sm text-muted">{iv.location_or_link}</p>
          )}
        </div>
        {canManage && iv.status === "scheduled" && (
          <div className="flex flex-shrink-0 gap-2">
            <button onClick={() => onReschedule?.(iv)} className="rounded-lg border border-gray-200 px-4 py-2 text-sm font-semibold text-ink hover:bg-surface">
              Reschedule
            </button>
            <button onClick={() => onComplete?.(iv)} className="rounded-lg border border-accent/30 px-4 py-2 text-sm font-semibold text-accent hover:bg-accent/5">
              Mark complete
            </button>
          </div>
        )}
      </div>
    </Card>
  );
}
