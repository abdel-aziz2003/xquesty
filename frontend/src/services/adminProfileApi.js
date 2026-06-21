/*
 * src/services/adminProfileApi.js
 * ===============================
 * MVC ROLE: MODEL (frontend, API client) for the admin's own profile + avatar.
 */

import api from "./authApi";

export async function getMyProfile() {
  const { data } = await api.get("/admin/me/profile");
  return data;
}
export async function updateMyProfile(payload) {
  const { data } = await api.put("/admin/me/profile", payload);
  return data;
}
export async function changeMyPassword(currentPassword, newPassword) {
  await api.put("/admin/me/password", {
    current_password: currentPassword,
    new_password: newPassword,
  });
}
export async function uploadMyAvatar(file) {
  const form = new FormData();
  form.append("file", file);
  const { data } = await api.post("/admin/me/avatar", form, {
    headers: { "Content-Type": "multipart/form-data" },
  });
  return data;
}
