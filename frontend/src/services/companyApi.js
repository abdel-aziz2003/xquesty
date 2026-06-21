/*
 * src/services/companyApi.js
 * ==========================
 * MVC ROLE: MODEL (frontend, API client). The data-access layer for company
 * profiles. It reuses the axios instance from authApi.js, so it automatically
 * inherits the Bearer-token request interceptor and the refresh-on-401 response
 * interceptor written in Sprint 2 — no token handling is duplicated here.
 *
 * Exposes the four calls the company page needs. Each returns parsed data.
 */

import api from "./authApi"; // axios instance with auth + refresh interceptors

/** GET the current recruiter's own company. Rejects with 404 if none exists. */
export async function getMyCompany() {
  const { data } = await api.get("/company/profile");
  return data;
}

/** POST a new company for the current recruiter. */
export async function createCompany(payload) {
  const { data } = await api.post("/company/profile", payload);
  return data;
}

/** PUT a (partial) update to the current recruiter's company. */
export async function updateCompany(payload) {
  const { data } = await api.put("/company/profile", payload);
  return data;
}

/** GET any company by its UUID (readable by any authenticated user). */
export async function getCompanyById(id) {
  const { data } = await api.get(`/company/profile/${id}`);
  return data;
}
