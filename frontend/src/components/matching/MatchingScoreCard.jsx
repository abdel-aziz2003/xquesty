/*
 * src/components/matching/MatchingScoreCard.jsx
 * =============================================
 * MVC ROLE: VIEW (frontend, presentational). One match result: overall score
 * ring, three sub-score bars, AI explanation, and context (candidate email for
 * recruiters, or job + actions for candidates). Shared by both matching pages.
 */

import { Card, ProgressRing } from "../dashboard/DashboardWidgets";
import { fmtSalary } from "../../utils/jobFormat";

function SubBar({ label, value }) {
  return (
    <div>
      <div className="mb-1 flex justify-between text-xs font-medium text-muted">
        <span>{label}</span>
        <span>{Math.round(value)}%</span>
      </div>
      <div className="h-1.5 w-full rounded-full bg-gray-100">
        <div className="h-1.5 rounded-full bg-brand" style={{ width: `${Math.min(value, 100)}%` }} />
      </div>
    </div>
  );
}

export default function MatchingScoreCard({ match, variant = "candidate", top = false, onView, onApply }) {
  const job = match.job;
  return (
    <Card className={`p-5 ${top ? "ring-1 ring-accent/40" : ""}`}>
      {top && (
        <span className="mb-3 inline-block rounded-full bg-accent/15 px-2.5 py-0.5 text-[11px] font-bold text-accent">
          {variant === "recruiter" ? "Top match" : "Best match"}
        </span>
      )}
      <div className="flex items-start gap-5">
        <ProgressRing percent={Math.round(match.score)} size={88} stroke={9} sublabel="match" />
        <div className="min-w-0 flex-1">
          {variant === "recruiter" ? (
            <h3 className="truncate text-lg font-bold text-ink">
              {match.candidate_email || `Candidate #${match.candidate_id}`}
            </h3>
          ) : (
            <>
              <h3 className="truncate text-lg font-bold text-ink">{job?.title || "Job"}</h3>
              <p className="truncate text-sm text-muted">
                {[job?.location, job?.employment_type].filter(Boolean).join(" · ")}
              </p>
            </>
          )}
          {match.explanation && <p className="mt-1 text-sm text-muted">{match.explanation}</p>}
          <div className="mt-3 grid grid-cols-1 gap-2 sm:grid-cols-3">
            <SubBar label="Skills" value={match.skills_score} />
            <SubBar label="Experience" value={match.experience_score} />
            <SubBar label="Education" value={match.education_score} />
          </div>
        </div>
      </div>

      {variant === "candidate" && job && (
        <div className="mt-4 flex items-center justify-between border-t border-gray-100 pt-4">
          <span className="text-sm font-semibold text-ink">{fmtSalary(job.salary_min, job.salary_max)}</span>
          <div className="flex gap-2">
            <button onClick={() => onView?.(job.id)} className="rounded-lg border border-gray-200 px-4 py-2 text-sm font-semibold text-ink hover:bg-surface">
              View job
            </button>
            <button onClick={() => onApply?.(job.id)} className="rounded-lg bg-brand px-4 py-2 text-sm font-bold text-white hover:bg-brand-dark">
              Apply
            </button>
          </div>
        </div>
      )}
    </Card>
  );
}
