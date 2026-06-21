/*
 * src/pages/Register.jsx
 * ======================
 * MVC ROLE: VIEW (frontend) with an inline CONTROLLER handler. The JSX form is
 * the View; the onSubmit handler is Controller logic — it validates input,
 * calls the register() action on the AuthContext/authApi Model, and navigates
 * on success.
 *
 * Registration form. Fields: email, password, role (candidate/recruiter).
 *
 * Flow: validate -> useAuth().register() -> on success navigate to /dashboard
 * (register auto-logs-in). Errors from the backend (e.g. 409 email taken) are
 * shown above the form.
 */

import { useState } from "react";
import { Link, useLocation, useNavigate } from "react-router-dom";

import { useAuth } from "../context/AuthContext";
import { IconEye, IconEyeOff, IconMail, IconLock, IconUser, IconArrowRight } from "../components/landing/Icons";

export default function Register() {
  const { register } = useAuth();
  const navigate = useNavigate();
  const location = useLocation();

  // After registering, return to the page the user came from (e.g. a public job
  // they wanted to apply to), else the dashboard.
  const from = location.state?.from?.pathname || "/dashboard";

  const [form, setForm] = useState({ email: "", password: "", role: "candidate" });
  const [showPw, setShowPw] = useState(false); // password visibility toggle
  const [error, setError] = useState("");
  const [submitting, setSubmitting] = useState(false);

  const update = (e) => setForm({ ...form, [e.target.name]: e.target.value });

  const onSubmit = async (e) => {
    e.preventDefault();
    setError("");

    // Client-side validation mirrors the backend rules (fast feedback).
    if (!form.email) return setError("Email is required.");
    if (form.password.length < 8)
      return setError("Password must be at least 8 characters.");

    setSubmitting(true);
    try {
      await register(form.email, form.password, form.role);
      navigate(from, { replace: true });
    } catch (err) {
      const detail = err?.response?.data?.detail;
      setError(
        typeof detail === "string"
          ? detail
          : Array.isArray(detail) && detail[0]?.msg
          ? detail[0].msg
          : "Registration failed. Please try again."
      );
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
          <h1 className="text-3xl font-bold tracking-tight text-ink">Create your account</h1>
          <p className="mt-2 text-muted">Join XQuesty in a few seconds.</p>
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
            <label htmlFor="password" className="ml-1 block text-sm font-semibold text-muted">Password</label>
            <div className="relative">
              <IconLock className="pointer-events-none absolute left-3 top-1/2 h-5 w-5 -translate-y-1/2 text-gray-400" />
              <input
                id="password" name="password" type={showPw ? "text" : "password"} required minLength={8} value={form.password} onChange={update}
                className="w-full rounded-xl border border-gray-300 bg-surface py-3 pl-10 pr-10 outline-none transition-all focus:border-brand focus:ring-2 focus:ring-brand"
                placeholder="At least 8 characters"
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

          <div className="space-y-2">
            <label htmlFor="role" className="ml-1 block text-sm font-semibold text-muted">I am a</label>
            <div className="relative">
              <IconUser className="pointer-events-none absolute left-3 top-1/2 h-5 w-5 -translate-y-1/2 text-gray-400" />
              <select
                id="role" name="role" value={form.role} onChange={update}
                className="w-full appearance-none rounded-xl border border-gray-300 bg-surface py-3 pl-10 pr-4 outline-none transition-all focus:border-brand focus:ring-2 focus:ring-brand"
              >
                <option value="candidate">Candidate (looking for jobs)</option>
                <option value="recruiter">Recruiter (hiring)</option>
              </select>
            </div>
          </div>

          <button
            type="submit" disabled={submitting}
            className="mt-2 flex w-full items-center justify-center gap-2 rounded-xl bg-brand py-4 font-bold text-white shadow-lg shadow-brand/20 transition-all hover:bg-brand-dark active:scale-[0.98] disabled:opacity-60"
          >
            {submitting ? "Creating account..." : "Create account"}
            {!submitting && <IconArrowRight className="h-5 w-5" />}
          </button>
        </form>

        <p className="mt-10 text-center text-sm text-muted">
          Already have an account?{" "}
          <Link to="/login" className="font-semibold text-brand hover:underline">Log in</Link>
        </p>
      </div>
    </div>
  );
}
