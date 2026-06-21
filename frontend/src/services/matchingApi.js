/*
 * src/services/matchingApi.js
 * ===========================
 * MVC ROLE: MODEL (frontend, API client) for the matching engine. Reuses authApi.
 */

import api from "./authApi";

/** Recruiter: recompute applicant match scores for a job. */
export async function recalcForJob(jobId) {
  const { data } = await api.post(`/matching/recalculate/job/${jobId}`);
  return data;
}

/** Recruiter: ranked match scores for an owned job. */
export async function listForJob(jobId) {
  const { data } = await api.get(`/matching/job/${jobId}`);
  return data;
}

/** Candidate: my match scores across jobs (recommendations). */
export async function listForCandidate() {
  const { data } = await api.get("/matching/candidate/me");
  return data;
}
