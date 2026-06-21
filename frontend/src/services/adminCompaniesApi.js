/*
 * src/services/adminCompaniesApi.js
 * =================================
 * MVC ROLE: MODEL (frontend, API client) for admin company control.
 */

import api from "./authApi";

export async function listCompanies({ q } = {}) {
  const { data } = await api.get("/admin/companies", { params: { q } });
  return data;
}
export async function getCompany(id) {
  const { data } = await api.get(`/admin/companies/${id}`);
  return data;
}
export async function updateCompany(id, payload) {
  const { data } = await api.put(`/admin/companies/${id}`, payload);
  return data;
}
export async function deleteCompany(id) {
  await api.delete(`/admin/companies/${id}`);
}
export async function companyJobs(id) {
  const { data } = await api.get(`/admin/companies/${id}/jobs`);
  return data;
}
export async function companyApplications(id) {
  const { data } = await api.get(`/admin/companies/${id}/applications`);
  return data;
}
export async function companyMatching(id) {
  const { data } = await api.get(`/admin/companies/${id}/matching`);
  return data;
}
