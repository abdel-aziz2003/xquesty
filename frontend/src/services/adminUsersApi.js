/*
 * src/services/adminUsersApi.js
 * =============================
 * MVC ROLE: MODEL (frontend, API client) for admin user + admin-user management.
 */

import api from "./authApi";

// ---- Non-admin users ----
// Returns { rows, total } — `total` comes from the X-Total-Count response header
// (Sprint 18 pagination) so the caller can render a pager. `limit`/`offset`
// default at the backend when omitted.
export async function listUsers({ role, q, limit, offset } = {}) {
  const res = await api.get("/admin/users", { params: { role, q, limit, offset } });
  const total = Number(res.headers["x-total-count"] ?? res.data.length);
  return { rows: res.data, total };
}
export async function getUser(id) {
  const { data } = await api.get(`/admin/users/${id}`);
  return data;
}
export async function createUser(payload) {
  const { data } = await api.post("/admin/users", payload);
  return data;
}
export async function updateUser(id, payload) {
  const { data } = await api.put(`/admin/users/${id}`, payload);
  return data;
}
export async function setUserStatus(id, isActive, reason) {
  const { data } = await api.put(`/admin/users/${id}/status`, { is_active: isActive, reason });
  return data;
}
export async function resetUserPassword(id, newPassword) {
  const { data } = await api.put(`/admin/users/${id}/password`, { new_password: newPassword });
  return data;
}
export async function deleteUser(id) {
  await api.delete(`/admin/users/${id}`);
}

// ---- Admin users ----
export async function listAdmins() {
  const { data } = await api.get("/admin/admin-users");
  return data;
}
export async function createAdmin(payload) {
  const { data } = await api.post("/admin/admin-users", payload);
  return data;
}
export async function updateAdmin(id, payload) {
  const { data } = await api.put(`/admin/admin-users/${id}`, payload);
  return data;
}
export async function setAdminStatus(id, isActive) {
  const { data } = await api.put(`/admin/admin-users/${id}/status`, { is_active: isActive });
  return data;
}
export async function deleteAdmin(id) {
  await api.delete(`/admin/admin-users/${id}`);
}
