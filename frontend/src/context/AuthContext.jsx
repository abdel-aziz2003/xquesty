/*
 * src/context/AuthContext.jsx
 * ===========================
 * MVC ROLE: MODEL (frontend, application state). This React Context is the
 * client-side store of "who is logged in" — the shared auth state that any
 * component can read. It delegates all network/storage work to the authApi
 * Model layer. (The action functions it exposes are thin coordinators over
 * that Model; the View components and RequireAuth Controller consume them.)
 *
 * The single source of truth for "who is logged in".
 *
 * WHY the Context API?
 *   Many components (navbar, dashboard, route guard) need to know the auth
 *   state. Passing it down through props ("prop drilling") would be painful.
 *   A React Context lets any descendant read the value with a hook — no
 *   threading props through every level.
 *
 * STATE FLOW
 *   AuthProvider holds { user, loading }. On mount it tries to RESTORE the
 *   session from localStorage tokens (via /auth/me). login()/register() set
 *   the user; logout() clears it. Components read everything via useAuth().
 */

import { createContext, useCallback, useContext, useEffect, useState } from "react";

import {
  getMe,
  login as apiLogin,
  logout as apiLogout,
  registerUser,
  tokenStore,
} from "../services/authApi";

const AuthContext = createContext(null);

export function AuthProvider({ children }) {
  const [user, setUser] = useState(null);
  // `loading` is true while we restore the session, so route guards wait
  // instead of bouncing a logged-in user to /login on first paint.
  const [loading, setLoading] = useState(true);

  // Restore session once, on app load / page refresh.
  useEffect(() => {
    async function restore() {
      if (tokenStore.access || tokenStore.refresh) {
        try {
          const me = await getMe(); // interceptor refreshes if access expired
          setUser(me);
        } catch {
          tokenStore.clear();
        }
      }
      setLoading(false);
    }
    restore();
  }, []);

  const login = useCallback(async (email, password, remember = true) => {
    await apiLogin({ email, password, remember });
    const me = await getMe();
    setUser(me);
    return me;
  }, []);

  const register = useCallback(
    async (email, password, role) => {
      await registerUser({ email, password, role });
      // Auto-login right after a successful registration.
      return login(email, password);
    },
    [login]
  );

  const logout = useCallback(async () => {
    await apiLogout();
    setUser(null);
  }, []);

  const value = {
    user,
    loading,
    isAuthenticated: !!user,
    login,
    register,
    logout,
  };

  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>;
}

/** Hook for components to read auth state and actions. */
// eslint-disable-next-line react-refresh/only-export-components -- useAuth ships beside its provider by design
export function useAuth() {
  const ctx = useContext(AuthContext);
  if (!ctx) {
    throw new Error("useAuth must be used inside <AuthProvider>");
  }
  return ctx;
}
