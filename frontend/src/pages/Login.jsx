/*
 * src/pages/Login.jsx
 * ===================
 * MVC ROLE: VIEW (frontend) with an inline CONTROLLER handler. The JSX is the
 * View (the login screen the user sees). The onSubmit handler is Controller
 * logic — it captures the event, calls the AuthContext/authApi Model, and
 * drives navigation on success. View + its event handler live together, as is
 * idiomatic in React.
 *
 * Login form. Fields: email, password.
 *
 * Flow: useAuth().login() -> on success navigate back to the page the user
 * originally wanted (RequireAuth stored it in location.state.from) or to
 * /dashboard. A wrong-credentials 401 is shown above the form.
 */

import { useState } from "react";
import { Link, useLocation, useNavigate } from "react-router-dom";

import { useAuth } from "../context/AuthContext";
import { IconEye, IconEyeOff, IconMail, IconLock, IconArrowRight } from "../components/landing/Icons";

export default function Login() {
  const { login } = useAuth();
  const navigate = useNavigate();
  const location = useLocation();

  // Where to go after login: the originally-requested page, else /dashboard.
  const from = location.state?.from?.pathname || "/dashboard";

  const [form, setForm] = useState({ email: "", password: "" });
  const [remember, setRemember] = useState(true); // "Remember me" -> localStorage
  const [showPw, setShowPw] = useState(false);     // password visibility toggle
  const [error, setError] = useState("");
  const [submitting, setSubmitting] = useState(false);

  const update = (e) => setForm({ ...form, [e.target.name]: e.target.value });

  const onSubmit = async (e) => {
    e.preventDefault();
    setError("");
    setSubmitting(true);
    try {
      await login(form.email, form.password, remember);
      navigate(from, { replace: true });
    } catch (err) {
      const detail = err?.response?.data?.detail;
      setError(typeof detail === "string" ? detail : "Login failed. Please try again.");
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <div className="flex min-h-screen items-center justify-center bg-[#f5f3ff] px-4 py-12">
      <div className="w-full max-w-md rounded-2xl border border-gray-200/60 bg-white p-10 shadow-xl shadow-brand/5 transition-all hover:shadow-2xl md:p-12">
        {/* Centered logo */}
        <Link to="/" className="mb-8 flex items-center justify-center gap-2 text-2xl font-extrabold text-brand">
          <span className="grid h-9 w-9 place-items-center rounded-lg bg-brand text-white">X</span>
          XQuesty
        </Link>
        {/* Centered header */}
        <div className="mb-8 text-center">
          <h1 className="text-3xl font-bold tracking-tight text-ink">Welcome back</h1>
          <p className="mt-2 text-muted">Log in to your account</p>
        </div>

        {error && (
          <div className="mb-5 rounded-xl border border-red-200 bg-red-50 px-4 py-2 text-sm text-red-600">
            {error}
          </div>
        )}

        <form onSubmit={onSubmit} className="space-y-5" noValidate>
          <div className="space-y-2">
            <label htmlFor="email" className="ml-1 block text-sm font-semibold text-muted">Email</label>
            <div className="relative">
              <IconMail className="pointer-events-none absolute left-3 top-1/2 h-5 w-5 -translate-y-1/2 text-gray-400" />
              <input
                id="email" name="email" type="email" required value={form.email} onChange={update}
                className="w-full rounded-xl border border-gray-300 bg-surface py-3 pl-10 pr-4 outline-none transition-all focus:border-brand focus:ring-2 focus:ring-brand"
                placeholder="you@example.com"
              />
            </div>
          </div>

          <div className="space-y-2">
            <div className="flex items-center justify-between px-1">
              <label htmlFor="password" className="block text-sm font-semibold text-muted">Password</label>
              <Link to="/forgot-password" className="text-xs font-semibold text-brand hover:underline">
                Forgot password?
              </Link>
            </div>
            <div className="relative">
              <IconLock className="pointer-events-none absolute left-3 top-1/2 h-5 w-5 -translate-y-1/2 text-gray-400" />
              <input
                id="password" name="password" type={showPw ? "text" : "password"} required value={form.password} onChange={update}
                className="w-full rounded-xl border border-gray-300 bg-surface py-3 pl-10 pr-10 outline-none transition-all focus:border-brand focus:ring-2 focus:ring-brand"
                placeholder="••••••••"
              />
              <button
                type="button" onClick={() => setShowPw((v) => !v)}
                className="absolute right-3 top-1/2 -translate-y-1/2 text-gray-400 hover:text-ink"
                aria-label={showPw ? "Hide password" : "Show password"}
              >
                {showPw ? <IconEyeOff /> : <IconEye />}
              </button>
            </div>
          </div>

          <label className="flex items-center gap-2 px-1 text-sm text-muted">
            <input
              type="checkbox" checked={remember} onChange={(e) => setRemember(e.target.checked)}
              className="h-4 w-4 rounded border-gray-300 text-brand focus:ring-brand"
            />
            Remember me on this device
          </label>

          <button
            type="submit" disabled={submitting}
            className="mt-2 flex w-full items-center justify-center gap-2 rounded-xl bg-brand py-4 font-bold text-white shadow-lg shadow-brand/20 transition-all hover:bg-brand-dark active:scale-[0.98] disabled:opacity-60"
          >
            {submitting ? "Logging in..." : "Log in"}
            {!submitting && <IconArrowRight className="h-5 w-5" />}
          </button>
        </form>

        <p className="mt-10 text-center text-sm text-muted">
          New to XQuesty?{" "}
          <Link to="/register" className="font-semibold text-brand hover:underline">Create an account</Link>
        </p>
      </div>
    </div>
  );
}
