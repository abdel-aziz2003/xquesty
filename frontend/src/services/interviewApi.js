/*
 * src/services/interviewApi.js
 * ============================
 * MVC ROLE: MODEL (frontend, API client) for interviews. Reuses authApi.
 */

import api from "./authApi";

/** Recruiter: schedule an interview for an application. */
export async function scheduleInterview(payload) {
  const { data } = await api.post("/interviews", payload);
  return data;
}

/** My interviews (candidate's own, or recruiter's across their jobs). */
export async function listMyInterviews() {
  const { data } = await api.get("/interviews/me");
  return data;
}

/** Interviews for a specific application. */
export async function listInterviewsForApplication(appId) {
  const { data } = await api.get(`/interviews/application/${appId}`);
  return data;
}

/** Recruiter: update (reschedule / status / notes). */
export async function updateInterview(id, payload) {
  const { data } = await api.put(`/interviews/${id}`, payload);
  return data;
}
