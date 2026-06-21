/*
 * src/pages/ForgotPassword.jsx
 * ============================
 * MVC ROLE: VIEW (frontend). A static informational page — no Controller logic
 * and no Model calls, because password reset has no backend yet.
 *
 * The Login page's "Forgot password?" link routes here. A real reset flow needs
 * backend support (a reset-token endpoint + transactional email), which does not
 * exist yet. Rather than show a fake form that silently does nothing, this page
 * is HONEST: it explains the feature is coming and points the user back to login
 * or to support. When the backend lands, replace this with the real email-entry
 * form (and document it in the Sprint that adds it).
 */

import { Link } from "react-router-dom";

export default function ForgotPassword() {
  return (
    <div className="flex min-h-screen items-center justify-center bg-[#f5f3ff] px-4 py-12">
      <div className="w-full max-w-md rounded-2xl border border-gray-200/60 bg-white p-10 shadow-xl shadow-brand/5 md:p-12">
        <Link to="/" className="mb-8 flex items-center justify-center gap-2 text-2xl font-extrabold text-brand">
          <span className="grid h-9 w-9 place-items-center rounded-lg bg-brand text-white">X</span>
          XQuesty
        </Link>
        <div className="mb-6 text-center">
          <h1 className="text-3xl font-bold tracking-tight text-ink">Reset your password</h1>
          <p className="mt-2 text-muted">Self-service password reset is coming soon.</p>
        </div>

        <div className="rounded-xl border border-brand/20 bg-brand/5 px-4 py-3 text-sm leading-relaxed text-ink">
          We're still building the email-based reset flow. In the meantime, please
          contact support at{" "}
          <a href="mailto:support@xquesty.com" className="font-semibold text-brand hover:underline">
            support@xquesty.com
          </a>{" "}
          and we'll help you regain access.
        </div>

        <Link
          to="/login"
          className="mt-6 inline-flex w-full items-center justify-center rounded-xl bg-brand py-4 font-bold text-white shadow-lg shadow-brand/20 transition-all hover:bg-brand-dark active:scale-[0.98]"
        >
          Back to log in
        </Link>
      </div>
    </div>
  );
}
