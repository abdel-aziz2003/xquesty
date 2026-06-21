/*
 * src/pages/Dashboard.jsx
 * =======================
 * MVC ROLE: CONTROLLER (frontend, navigation/dispatch). This page no longer
 * renders UI itself — it is a thin ROLE DISPATCHER. It reads the logged-in
 * user's role from the AuthContext Model and renders the matching role-specific
 * dashboard View:
 *
 *   role === "candidate"  -> <CandidateDashboard/>   (Sprint 3)
 *   role === "recruiter"  -> <RecruiterDashboard/>   (Sprint 4)
 *   anything else         -> a minimal fallback (e.g. admin, future roles)
 *
 * WHY a dispatcher? The route table (App.jsx) points /dashboard here once, and
 * this component decides which professional dashboard to show. That keeps a
 * single protected entry point while giving every role its OWN dashboard.
 */

import { useNavigate } from "react-router-dom";

import { useAuth } from "../context/AuthContext";
import CandidateDashboard from "./CandidateDashboard";
import RecruiterDashboard from "./RecruiterDashboard";
import AdminDashboard from "./AdminDashboard";

export default function Dashboard() {
  const { user, logout } = useAuth();
  const navigate = useNavigate();

  if (user?.role === "candidate") return <CandidateDashboard />;
  if (user?.role === "recruiter") return <RecruiterDashboard />;
  if (user?.role === "admin") return <AdminDashboard />;

  // Fallback for roles without a dedicated dashboard yet (e.g. admin).
  const onLogout = async () => {
    await logout();
    navigate("/");
  };
  return (
    <div className="grid min-h-screen place-items-center bg-surface px-6 text-center">
      <div>
        <h1 className="text-2xl font-bold text-ink">Welcome to XQuesty</h1>
        <p className="mt-2 text-muted">
          Signed in as {user?.email} ({user?.role || "unknown role"}).
        </p>
        <p className="mt-1 text-sm text-muted">
          No dashboard is configured for this role yet.
        </p>
        <button
          onClick={onLogout}
          className="mt-6 rounded-lg border border-brand px-4 py-2 text-sm font-semibold text-brand transition hover:bg-brand hover:text-white"
        >
          Log out
        </button>
      </div>
    </div>
  );
}
