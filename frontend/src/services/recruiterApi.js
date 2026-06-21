/*
 * src/services/recruiterApi.js
 * ============================
 * MVC ROLE: MODEL (frontend, API client). The data-access layer for recruiter
 * profiles. It reuses the axios instance from authApi.js, so it inherits the
 * Bearer-token request interceptor and the refresh-on-401 response interceptor
 * written in Sprint 2 — no token handling is duplicated here.
 */

import api from "./authApi"; // axios instance with auth + refresh interceptors

const API_BASE = import.meta.env.VITE_API_BASE_URL || "http://localhost:8000";

/**
 * Resolve an avatar URL returned by the API into something an <img> can load:
 *   - "/files/avatars/..." (an uploaded picture)     -> prefix the API origin
 *   - "/avatars/recruiter-*.svg" (a static fallback) -> served from the frontend
 *   - "http(s)://..." (absolute) -> used as-is
 * Empty/missing -> the generic recruiter fallback so the UI never breaks.
 */
export function resolveAvatarUrl(url) {
  if (!url) return "/avatars/recruiter-generic.svg";
  if (url.startsWith("http://") || url.startsWith("https://")) return url;
  if (url.startsWith("/files/")) return `${API_BASE}${url}`;
  return url; // frontend-served public asset (e.g. /avatars/...)
}

/** GET the current recruiter's own profile. Rejects with 404 if none exists. */
export async function getMyProfile() {
  const { data } = await api.get("/recruiter/profile");
  return data;
}

/** POST a new profile for the current recruiter. */
export async function createProfile(payload) {
  const { data } = await api.post("/recruiter/profile", payload);
  return data;
}

/** PUT a (partial) update to the current recruiter's profile. */
export async function updateProfile(payload) {
  const { data } = await api.put("/recruiter/profile", payload);
  return data;
}

// --- Recruiter Dashboard & Settings upgrade (Sprint 11) --------------------

/** GET the combined account + profile used by the settings page + dropdown. */
export async function getMe() {
  const { data } = await api.get("/recruiter/me");
  return data;
}

/** PUT a (partial) update to the recruiter's profile (upsert). */
export async function updateMe(payload) {
  const { data } = await api.put("/recruiter/me", payload);
  return data;
}

/** POST an avatar image file (multipart). Returns the refreshed /me payload. */
export async function uploadAvatar(file) {
  const form = new FormData();
  form.append("file", file);
  const { data } = await api.post("/recruiter/me/avatar", form, {
    headers: { "Content-Type": "multipart/form-data" },
  });
  return data;
}

/** PUT a new login email (re-auth with current password). */
export async function changeEmail(newEmail, currentPassword) {
  const { data } = await api.put("/recruiter/me/email", {
    new_email: newEmail,
    current_password: currentPassword,
  });
  return data;
}

/** PUT a password change (current + new). 204 No Content on success. */
export async function changePassword(currentPassword, newPassword) {
  await api.put("/recruiter/me/password", {
    current_password: currentPassword,
    new_password: newPassword,
  });
}

/** GET full details for a candidate who applied to one of the recruiter's jobs. */
export async function getCandidateDetails(candidateId) {
  const { data } = await api.get(`/recruiter/candidates/${candidateId}`);
  return data;
}
