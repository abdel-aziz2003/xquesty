/*
 * src/services/applicationApi.js
 * ==============================
 * MVC ROLE: MODEL (frontend, API client) for applications. Reuses the authApi
 * axios instance (Bearer + refresh inherited).
 */

import api from "./authApi";

/** Candidate: apply to a job. */
export async function applyToJob(payload) {
  const { data } = await api.post("/applications", payload);
  return data;
}

/** Candidate: list own applications (with nested job). */
export async function listMyApplications() {
  const { data } = await api.get("/applications/me");
  return data;
}

/** Candidate: withdraw an application. */
export async function withdrawApplication(id) {
  await api.delete(`/applications/${id}`);
}

/** Recruiter: list applicants for a job the recruiter owns. */
export async function listApplicantsForJob(jobId) {
  const { data } = await api.get(`/applications/job/${jobId}`);
  return data;
}

/** Recruiter: change an application's status. */
export async function updateApplicationStatus(id, status) {
  const { data } = await api.put(`/applications/${id}/status`, { status });
  return data;
}
