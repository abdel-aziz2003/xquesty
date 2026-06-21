/*
 * src/services/authApi.js
 * =======================
 * MVC ROLE: MODEL (frontend). This is the API client + token storage layer —
 * it owns how auth data is fetched from the backend and how the JWTs are
 * persisted in localStorage. It holds no UI (View) and no event handling
 * (Controller); it is the frontend's data/access layer.
 *
 * The one place that talks to the backend's /auth endpoints.
 *
 * It exports:
 *   - tokenStore          : read/write the JWTs in localStorage
 *   - an axios instance    : auto-attaches the access token + auto-refreshes on 401
 *   - registerUser, login, logout, refresh, getMe : the five auth calls
 */

import axios from "axios";

const API_BASE = import.meta.env.VITE_API_BASE_URL || "http://localhost:8000";

// --- Token storage (localStorage / sessionStorage) ---------------------
// "Remember me" decides WHERE the JWTs live:
//   - remember = true  -> localStorage   (survives closing the browser)
//   - remember = false -> sessionStorage (cleared when the tab closes)
// Reads check both so the rest of the app doesn't care which was used.
const ACCESS_KEY = "xq_access";
const REFRESH_KEY = "xq_refresh";

/** Whichever Web Storage currently holds the session (localStorage wins). */
function activeStorage() {
  if (localStorage.getItem(ACCESS_KEY) || localStorage.getItem(REFRESH_KEY)) return localStorage;
  if (sessionStorage.getItem(ACCESS_KEY) || sessionStorage.getItem(REFRESH_KEY)) return sessionStorage;
  return null;
}

export const tokenStore = {
  get access() {
    return localStorage.getItem(ACCESS_KEY) || sessionStorage.getItem(ACCESS_KEY);
  },
  get refresh() {
    return localStorage.getItem(REFRESH_KEY) || sessionStorage.getItem(REFRESH_KEY);
  },
  /**
   * Persist tokens.
   * @param remember  true -> localStorage, false -> sessionStorage,
   *                  omitted -> keep the current location (used by token refresh).
   */
  set(access, refresh, remember) {
    let store;
    if (remember === true) store = localStorage;
    else if (remember === false) store = sessionStorage;
    else store = activeStorage() || localStorage;

    // When login explicitly picks a storage, clear the other to avoid stale dupes.
    if (remember === true || remember === false) {
      const other = store === localStorage ? sessionStorage : localStorage;
      other.removeItem(ACCESS_KEY);
      other.removeItem(REFRESH_KEY);
    }
    if (access) store.setItem(ACCESS_KEY, access);
    if (refresh) store.setItem(REFRESH_KEY, refresh);
  },
  clear() {
    localStorage.removeItem(ACCESS_KEY);
    localStorage.removeItem(REFRESH_KEY);
    sessionStorage.removeItem(ACCESS_KEY);
    sessionStorage.removeItem(REFRESH_KEY);
  },
};

// --- Axios instance ----------------------------------------------------
// Sprint 18: a request timeout is the safety net against "infinite Loading".
// If the backend hangs (or the network drops), axios aborts after TIMEOUT_MS
// and the promise REJECTS, so every page's .catch(...) can show an error state
// instead of spinning forever. 20s is far above our optimized p99 (~0.6s).
const TIMEOUT_MS = 20000;
const api = axios.create({ baseURL: API_BASE, timeout: TIMEOUT_MS });

// REQUEST interceptor: attach the access token to every call.
api.interceptors.request.use((config) => {
  const token = tokenStore.access;
  if (token) config.headers.Authorization = `Bearer ${token}`;
  return config;
});

// RESPONSE interceptor: on a 401, try ONE refresh, then retry the request.
let refreshPromise = null;
api.interceptors.response.use(
  (response) => response,
  async (error) => {
    const original = error.config;
    // Flag aborted/timed-out requests so the UI can show a "took too long"
    // message rather than a generic failure (Sprint 18).
    if (error.code === "ECONNABORTED" || error.message?.includes("timeout")) {
      error.isTimeout = true;
    }
    const is401 = error.response?.status === 401;

    if (is401 && !original._retry && tokenStore.refresh) {
      original._retry = true;
      try {
        // Share one in-flight refresh among parallel 401s.
        refreshPromise =
          refreshPromise ||
          axios.post(`${API_BASE}/auth/refresh`, { refresh_token: tokenStore.refresh });
        const { data } = await refreshPromise;
        refreshPromise = null;

        tokenStore.set(data.access_token);
        original.headers.Authorization = `Bearer ${data.access_token}`;
        return api(original); // retry the original request once
      } catch (refreshError) {
        refreshPromise = null;
        tokenStore.clear(); // refresh failed → force re-login
        return Promise.reject(refreshError);
      }
    }
    return Promise.reject(error);
  }
);

// --- The five auth calls ----------------------------------------------

/** Create an account. Returns the created user (no tokens yet). */
export async function registerUser({ email, password, role }) {
  const { data } = await api.post("/auth/register", { email, password, role });
  return data;
}

/**
 * Log in (OAuth2 form). Stores both tokens. Returns the token payload.
 * `remember` decides token persistence (see tokenStore): true -> localStorage
 * (default, survives a browser restart), false -> sessionStorage (tab-only).
 */
export async function login({ email, password, remember = true }) {
  const form = new URLSearchParams();
  form.append("username", email); // backend expects `username` = the email
  form.append("password", password);
  const { data } = await axios.post(`${API_BASE}/auth/login`, form, {
    headers: { "Content-Type": "application/x-www-form-urlencoded" },
  });
  tokenStore.set(data.access_token, data.refresh_token, remember);
  return data;
}

/** Best-effort server logout, then always clear local tokens. */
export async function logout() {
  try {
    await api.post("/auth/logout");
  } catch {
    /* ignore — we clear tokens regardless */
  }
  tokenStore.clear();
}

/** Exchange the refresh token for a new access token. */
export async function refresh() {
  const { data } = await axios.post(`${API_BASE}/auth/refresh`, {
    refresh_token: tokenStore.refresh,
  });
  tokenStore.set(data.access_token);
  return data;
}

/** Get the current authenticated user. */
export async function getMe() {
  const { data } = await api.get("/auth/me");
  return data;
}

export default api;
