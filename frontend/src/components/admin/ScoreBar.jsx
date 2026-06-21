/*
 * src/components/admin/ScoreBar.jsx
 * =================================
 * MVC ROLE: VIEW (frontend, presentational). A small labeled progress bar for a
 * sub-score (Skills/Experience/Education). The score color helper lives in
 * utils/score.js so this file only exports a component (fast-refresh friendly).
 */

export function ScoreBar({ label, value = 0 }) {
  const pct = Math.max(0, Math.min(100, Math.round(value)));
  return (
    <div>
      <div className="mb-0.5 flex items-center justify-between text-[11px] text-muted">
        <span>{label}</span>
        <span className="font-semibold">{pct}%</span>
      </div>
      <div className="h-1.5 w-full rounded-full bg-gray-100">
        <div className="h-1.5 rounded-full bg-brand" style={{ width: `${pct}%` }} />
      </div>
    </div>
  );
}
