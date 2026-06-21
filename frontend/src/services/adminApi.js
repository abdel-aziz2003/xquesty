/*
 * src/services/adminApi.js
 * ========================
 * MVC ROLE: MODEL (frontend, API client) for the admin panel. Reuses authApi.
 */

import api from "./authApi";

export async function getAdminStats() {
  const { data } = await api.get("/admin/stats");
  return data;
}

export async function listUsers(role) {
  const { data } = await api.get("/admin/users", { params: role ? { role } : {} });
  return data;
}

export async function setUserStatus(id, isActive) {
  const { data } = await api.put(`/admin/users/${id}/status`, { is_active: isActive });
  return data;
}

export async function listAdminJobs() {
  const { data } = await api.get("/admin/jobs");
  return data;
}

export async function listAdminCompanies() {
  const { data } = await api.get("/admin/companies");
  return data;
}
