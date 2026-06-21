/*
 * src/services/adminMatchingApi.js
 * ================================
 * MVC ROLE: MODEL (frontend, API client) for admin matching records + apps list.
 */

import api from "./authApi";

export async function listMatchingRecords(filters = {}) {
  const { data } = await api.get("/admin/matching-records", { params: filters });
  return data;
}

export async function listApplications({ q, status } = {}) {
  const { data } = await api.get("/admin/applications", { params: { q, status } });
  return data;
}
