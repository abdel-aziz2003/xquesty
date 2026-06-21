/*
 * src/services/adminJobsApi.js
 * ============================
 * MVC ROLE: MODEL (frontend, API client) for admin job control.
 */

import api from "./authApi";

export async function listJobs({ q, status, company_id, recruiter_id } = {}) {
  const { data } = await api.get("/admin/jobs", { params: { q, status, company_id, recruiter_id } });
  return data;
}
export async function getJob(id) {
  const { data } = await api.get(`/admin/jobs/${id}`);
  return data;
}
export async function updateJob(id, payload) {
  const { data } = await api.put(`/admin/jobs/${id}`, payload);
  return data;
}
export async function deleteJob(id) {
  await api.delete(`/admin/jobs/${id}`);
}
export async function jobApplications(id) {
  const { data } = await api.get(`/admin/jobs/${id}/applications`);
  return data;
}
export async function jobMatching(id) {
  const { data } = await api.get(`/admin/jobs/${id}/matching`);
  return data;
}
