/*
 * src/services/apiKeysApi.js
 * ==========================
 * MVC ROLE: MODEL (frontend, API client) for API keys. The full key is never
 * returned by the backend — only the masked form.
 */

import api from "./authApi";

export async function listApiKeys() {
  const { data } = await api.get("/admin/settings/api-keys");
  return data;
}
export async function saveApiKey(provider, key) {
  const { data } = await api.post("/admin/settings/api-keys", { provider, key });
  return data;
}
export async function updateApiKey(id, payload) {
  const { data } = await api.put(`/admin/settings/api-keys/${id}`, payload);
  return data;
}
export async function deleteApiKey(id) {
  await api.delete(`/admin/settings/api-keys/${id}`);
}
