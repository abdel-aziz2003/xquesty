/*
 * src/components/recruiter/RecruiterAccountSettings.jsx
 * ====================================================
 * MVC ROLE: VIEW + inline CONTROLLER (frontend). The "Account" tab of the
 * recruiter settings page — changes the login email. The current password is
 * required to re-authenticate the change (PUT /recruiter/me/email).
 */

import { useState } from "react";

import { changeEmail } from "../../services/recruiterApi";

const inputCls =
  "w-full rounded-xl border border-gray-200 bg-white px-4 py-2.5 text-sm text-ink outline-none focus:border-brand focus:ring-2 focus:ring-brand/30";

export default function RecruiterAccountSettings({ me, onRefresh }) {
  const [newEmail, setNewEmail] = useState("");
  const [password, setPassword] = useState("");
  const [status, setStatus] = useState({ type: "idle", msg: "" });

  const onSubmit = async (e) => {
    e.preventDefault();
    setStatus({ type: "saving", msg: "" });
    try {
      await changeEmail(newEmail.trim(), password);
      setPassword("");
      setNewEmail("");
      setStatus({ type: "ok", msg: "Email updated." });
      onRefresh?.();
    } catch (err) {
      const detail = err?.response?.data?.detail;
      setStatus({ type: "error", msg: typeof detail === "string" ? detail : "Could not change your email." });
    }
  };

  return (
    <form onSubmit={onSubmit} className="max-w-lg space-y-5">
      <div>
        <h3 className="text-lg font-bold text-ink">Account email</h3>
        <p className="text-sm text-muted">
          Current email: <span className="font-semibold text-ink">{me?.email}</span>
        </p>
      </div>

      <label className="block">
        <span className="mb-1.5 block text-sm font-semibold text-ink">New email</span>
        <input
          type="email"
          required
          className={inputCls}
          value={newEmail}
          onChange={(e) => setNewEmail(e.target.value)}
          placeholder="you@company.com"
        />
      </label>

      <label className="block">
        <span className="mb-1.5 block text-sm font-semibold text-ink">Current password</span>
        <input
          type="password"
          required
          className={inputCls}
          value={password}
          onChange={(e) => setPassword(e.target.value)}
          placeholder="Confirm it's you"
        />
      </label>

      <div className="flex items-center gap-4">
        <button
          type="submit"
          disabled={status.type === "saving"}
          className="rounded-full bg-brand px-6 py-2.5 text-sm font-bold text-white shadow-md shadow-brand/20 transition hover:bg-brand-dark disabled:opacity-60"
        >
          {status.type === "saving" ? "Updating…" : "Update email"}
        </button>
        {status.type === "ok" && <span className="text-sm font-semibold text-accent">{status.msg}</span>}
        {status.type === "error" && <span className="text-sm font-semibold text-red-600">{status.msg}</span>}
      </div>
    </form>
  );
}
