/*
 * src/services/dashboardApi.js
 * ============================
 * MVC ROLE: MODEL (frontend, API client) for the dashboard stats endpoints.
 * Reuses the authApi axios instance.
 */

import api from "./authApi";

/** Recruiter dashboard live stats (Sprint 11). */
export async function getRecruiterDashboard() {
  const { data } = await api.get("/dashboard/recruiter");
  return data;
}

/** Candidate dashboard live stats (Sprint 12). */
export async function getCandidateDashboard() {
  const { data } = await api.get("/dashboard/candidate");
  return data;
}
