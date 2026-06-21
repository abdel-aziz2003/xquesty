/*
 * src/services/api.js
 * ===================
 * MVC ROLE: MODEL (frontend, API client). Encapsulates how the app talks to the
 * backend (here: the /health ping). It is the data-access layer — no UI, no
 * event handling.
 *
 * The single place that knows HOW to talk to the backend.
 *
 * Every component that needs data imports a function from here instead
 * of calling fetch() directly. That keeps the base URL and request
 * details in ONE file, so when the backend address changes we edit one
 * line, not fifty.
 */

// Vite exposes env vars that start with VITE_ on import.meta.env.
// We fall back to localhost:8000 so the app works even before you
// create a frontend/.env file.
const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || "http://localhost:8000";

/**
 * Ping the backend health endpoint.
 * Returns the parsed JSON, e.g. { status: "ok" }.
 */
export async function getApiHealth() {
  const response = await fetch(`${API_BASE_URL}/health`);
  if (!response.ok) {
    throw new Error(`Backend responded with ${response.status}`);
  }
  return response.json();
}
