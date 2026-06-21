/*
 * src/components/RequireAuth.jsx
 * ==============================
 * MVC ROLE: CONTROLLER (frontend, navigation/protected-route logic). It reads
 * auth state from the Model (AuthContext) and decides what happens: wait while
 * restoring, redirect guests to /login, or render the protected View. It is
 * pure control flow — it renders no UI of its own beyond a loading line.
 *
 * Route guard. Wrap any protected element with it:
 *
 *   <Route path="/dashboard"
 *          element={<RequireAuth><Dashboard/></RequireAuth>} />
 *
 * Logic:
 *   - while the session is being restored (loading) -> show a spinner/text,
 *     so we don't wrongly redirect a user who IS logged in.
 *   - not authenticated -> redirect to /login, remembering where they wanted
 *     to go (location state), so login can send them back.
 *   - authenticated -> render the protected children.
 */

import { Navigate, useLocation } from "react-router-dom";

import { useAuth } from "../context/AuthContext";

export default function RequireAuth({ children }) {
  const { isAuthenticated, loading } = useAuth();
  const location = useLocation();

  if (loading) {
    return (
      <div className="grid min-h-screen place-items-center text-muted">
        Loading...
      </div>
    );
  }

  if (!isAuthenticated) {
    return <Navigate to="/login" state={{ from: location }} replace />;
  }

  return children;
}
