/*
 * src/utils/applicationFormat.js
 * ==============================
 * VIEW helper — application status badge classes + labels, shared by candidate
 * and recruiter application views.
 */

export const APP_STATUS_BADGE = {
  applied: "bg-brand/10 text-brand",
  reviewing: "bg-gray-100 text-muted",
  shortlisted: "bg-accent/15 text-accent",
  accepted: "bg-accent/15 text-accent",
  rejected: "bg-red-50 text-red-600",
};

export const APP_STATUSES = ["applied", "reviewing", "shortlisted", "rejected", "accepted"];
