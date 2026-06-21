/*
 * src/services/cvApi.js
 * =====================
 * MVC ROLE: MODEL (frontend, API client) for CVs. Reuses the authApi axios
 * instance; uploads use multipart FormData (axios sets the boundary).
 */

import api from "./authApi";

/** Upload a CV file (multipart). */
export async function uploadCV(file) {
  const fd = new FormData();
  fd.append("file", file);
  const { data } = await api.post("/cvs/upload", fd);
  return data;
}

/** List the candidate's CVs. */
export async function listMyCVs() {
  const { data } = await api.get("/cvs/me");
  return data;
}

/** Delete a CV. */
export async function deleteCV(id) {
  await api.delete(`/cvs/${id}`);
}

/** Resolve a stored file_url to an absolute backend URL. */
export function fileUrl(path) {
  const base = import.meta.env.VITE_API_BASE_URL || "http://localhost:8000";
  return `${base}${path}`;
}
