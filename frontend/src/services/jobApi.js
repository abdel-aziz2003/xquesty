/*
 * src/services/jobApi.js
 * ======================
 * MVC ROLE: MODEL (frontend, API client) for job offers. Reuses the authApi
 * axios instance (Bearer + refresh interceptors inherited).
 */

import api from "./authApi";

/** GET the current recruiter's own jobs. */
export async function listMyJobs() {
  const { data } = await api.get("/jobs");
  return data;
}

/** GET a single job by id. */
export async function getJob(id) {
  const { data } = await api.get(`/jobs/${id}`);
  return data;
}

/** POST a new job. */
export async function createJob(payload) {
  const { data } = await api.post("/jobs", payload);
  return data;
}

/** PUT a (partial) update to a job. */
export async function updateJob(id, payload) {
  const { data } = await api.put(`/jobs/${id}`, payload);
  return data;
}

/** DELETE a job. */
export async function deleteJob(id) {
  await api.delete(`/jobs/${id}`);
}

// --- Job management upgrade (Sprint 6) -------------------------------------

/** PUT disable a job (hidden from public/candidate views). */
export async function disableJob(id) {
  const { data } = await api.put(`/jobs/${id}/disable`);
  return data;
}

/** PUT re-enable a previously disabled job. */
export async function enableJob(id) {
  const { data } = await api.put(`/jobs/${id}/enable`);
  return data;
}

/** PUT archive/remove a job (kept for history, hidden). */
export async function archiveJob(id) {
  const { data } = await api.put(`/jobs/${id}/archive`);
  return data;
}

/** GET enriched applicants for an owned job (candidate summary + match score). */
export async function listJobApplicants(id) {
  const { data } = await api.get(`/jobs/${id}/applications`);
  return data;
}
