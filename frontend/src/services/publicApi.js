/*
 * src/services/publicApi.js
 * =========================
 * MVC ROLE: MODEL (frontend, API client) for public job links. The public
 * GET/apply calls work without auth (authApi only attaches a token if present);
 * createPublicLink is recruiter-authenticated.
 */

import api from "./authApi";

/** Recruiter: create (or fetch) a job's public share link. */
export async function createPublicLink(jobId) {
  const { data } = await api.post(`/jobs/${jobId}/public-link`);
  return data;
}

/** Recruiter: regenerate a job's public link (old slug stops resolving). */
export async function regeneratePublicLink(jobId) {
  const { data } = await api.put(`/jobs/${jobId}/public-link/regenerate`);
  return data;
}

/** Public: fetch a job by its share slug (no auth needed). */
export async function getPublicJob(slug) {
  const { data } = await api.get(`/public/jobs/${slug}`);
  return data;
}

/** Public: apply anonymously via a share slug. */
export async function publicApply(slug, payload) {
  const { data } = await api.post(`/public/jobs/${slug}/apply`, payload);
  return data;
}
