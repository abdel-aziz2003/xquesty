/*
 * src/utils/jobFormat.js
 * ======================
 * MVC ROLE: small VIEW helper (presentational formatting) for job offers —
 * status badge classes + salary range formatting. Shared by the job list and
 * job details pages.
 */

/** Tailwind classes for a job status pill. */
export const STATUS_BADGE = {
  open: "bg-accent/15 text-accent",
  draft: "bg-gray-100 text-muted",
  closed: "bg-red-50 text-red-600",
  archived: "bg-amber-100 text-amber-700",
};

/** Format a salary range like "$140k – $180k". */
export function fmtSalary(min, max) {
  const k = (n) => `$${Math.round(n / 1000)}k`;
  if (min && max) return `${k(min)} – ${k(max)}`;
  if (min) return `From ${k(min)}`;
  if (max) return `Up to ${k(max)}`;
  return "";
}
