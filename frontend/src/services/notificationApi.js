/*
 * src/services/notificationApi.js
 * ===============================
 * MVC ROLE: MODEL (frontend, API client) for notifications. Reuses authApi.
 */

import api from "./authApi";

export async function listNotifications() {
  const { data } = await api.get("/notifications");
  return data;
}

export async function unreadCount() {
  const { data } = await api.get("/notifications/unread-count");
  return data.unread ?? 0;
}

export async function markNotificationRead(id) {
  const { data } = await api.put(`/notifications/${id}/read`);
  return data;
}

export async function markAllNotificationsRead() {
  const { data } = await api.put("/notifications/read-all");
  return data;
}
