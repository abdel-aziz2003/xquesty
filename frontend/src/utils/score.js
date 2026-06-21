/*
 * src/utils/score.js
 * ==================
 * MVC ROLE: MODEL helper (frontend). Color class for a match score band.
 */

export function scoreColor(score) {
  if (score >= 80) return "text-accent";
  if (score >= 60) return "text-amber-600";
  return "text-muted";
}
