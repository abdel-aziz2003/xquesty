/*
 * src/services/candidateApi.js
 * ============================
 * MVC ROLE: MODEL (frontend, API client). The data-access layer for candidate
 * profiles. It reuses the axios instance from authApi.js, so it automatically
 * inherits the Bearer-token request interceptor and the refresh-on-401 response
 * interceptor written in Sprint 2 — no token handling is duplicated here.
 *
 * Exposes the four calls the profile page needs. Each returns parsed data.
 */

import api from "./authApi"; // axios instance with auth + refresh interceptors

const API_BASE = import.meta.env.VITE_API_BASE_URL || "http://localhost:8000";

/**
 * Resolve an avatar URL returned by the API into something an <img> can load:
 *   - "/files/avatars/..." (an uploaded picture)  -> prefix the API origin
 *   - "/avatars/candidate-*.svg" (a static fallback) -> served from the frontend
 *   - "http(s)://..." (absolute) -> used as-is
 * Empty/missing -> the generic fallback so the UI never shows a broken image.
 */
export function resolveAvatarUrl(url) {
  if (!url) return "/avatars/candidate-generic.svg";
  if (url.startsWith("http://") || url.startsWith("https://")) return url;
  if (url.startsWith("/files/")) return `${API_BASE}${url}`;
  return url; // frontend-served public asset (e.g. /avatars/...)
}

/** GET the current candidate's own profile. Rejects with 404 if none exists. */
export async function getMyProfile() {
  const { data } = await api.get("/candidate/profile");
  return data;
}

// --- Sprint 12: settings (account + profile), avatar, recommended jobs -----

/** GET the combined account + profile used by the settings page. */
export async function getMe() {
  const { data } = await api.get("/candidate/me");
  return data;
}

/** PUT a (partial) update to the candidate's profile (upsert). */
export async function updateMe(payload) {
  const { data } = await api.put("/candidate/me", payload);
  return data;
}

/** POST an avatar image file (multipart). Returns the refreshed /me payload. */
export async function uploadAvatar(file) {
  const form = new FormData();
  form.append("file", file);
  const { data } = await api.post("/candidate/me/avatar", form, {
    headers: { "Content-Type": "multipart/form-data" },
  });
  return data;
}

/** PUT a new login email (re-auth with current password). */
export async function changeEmail(newEmail, currentPassword) {
  const { data } = await api.put("/candidate/me/email", {
    new_email: newEmail,
    current_password: currentPassword,
  });
  return data;
}

/** PUT a password change (current + new). 204 No Content on success. */
export async function changePassword(currentPassword, newPassword) {
  await api.put("/candidate/me/password", {
    current_password: currentPassword,
    new_password: newPassword,
  });
}

/**
 * GET recommended (open) jobs with optional search/location/skills + pagination.
 * Returns { items, total, page, limit, pages }.
 */
export async function getRecommendedJobs({ search, location, skills, page = 1, limit = 10 } = {}) {
  const { data } = await api.get("/candidate/recommended-jobs", {
    params: { search: search || undefined, location: location || undefined, skills: skills || undefined, page, limit },
  });
  return data;
}

/** GET full candidate-facing details for one job (company + match + applied). */
export async function getCandidateJob(jobId) {
  const { data } = await api.get(`/candidate/jobs/${jobId}`);
  return data;
}

/** POST a new profile for the current candidate. */
export async function createProfile(payload) {
  const { data } = await api.post("/candidate/profile", payload);
  return data;
}

/** PUT a (partial) update to the current candidate's profile. */
export async function updateProfile(payload) {
  const { data } = await api.put("/candidate/profile", payload);
  return data;
}

/** GET any profile by its UUID (readable by any authenticated user). */
export async function getProfileById(id) {
  const { data } = await api.get(`/candidate/profile/${id}`);
  return data;
}
