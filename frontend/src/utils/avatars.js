/*
 * src/utils/avatars.js
 * ====================
 * MVC ROLE: MODEL helper (frontend). Resolves the avatar image to show for a
 * user: the uploaded image if any, otherwise a local fallback SVG picked by
 * (role, gender). No image URLs are ever required from the user.
 */

import adminAvatar from "../assets/avatars/admin.svg";
import recruiterAvatar from "../assets/avatars/recruiter.svg";
import candidateMale from "../assets/avatars/candidate-male.svg";
import candidateFemale from "../assets/avatars/candidate-female.svg";
import candidateGeneric from "../assets/avatars/candidate-generic.svg";

const API_BASE = import.meta.env.VITE_API_BASE_URL || "http://localhost:8000";

/** The local fallback avatar for a (role, gender). */
export function fallbackAvatar(role, gender) {
  if (role === "admin") return adminAvatar;
  if (role === "recruiter") return recruiterAvatar;
  const g = (gender || "").toLowerCase();
  if (g === "male") return candidateMale;
  if (g === "female") return candidateFemale;
  return candidateGeneric;
}

/**
 * Resolve an avatar src. `avatarUrl` may be an absolute URL, a backend `/files/…`
 * path (prefixed with the API base), or empty (-> fallback by role/gender).
 */
export function resolveAvatar({ avatarUrl, role, gender } = {}) {
  if (avatarUrl) {
    if (/^https?:\/\//i.test(avatarUrl)) return avatarUrl;
    if (avatarUrl.startsWith("/files")) return `${API_BASE}${avatarUrl}`;
    return avatarUrl;
  }
  return fallbackAvatar(role, gender);
}
