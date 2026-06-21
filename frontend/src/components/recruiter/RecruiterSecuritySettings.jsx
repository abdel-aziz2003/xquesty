/*
 * src/components/recruiter/RecruiterSecuritySettings.jsx
 * =====================================================
 * MVC ROLE: VIEW + inline CONTROLLER (frontend). The "Security" tab of the
 * recruiter settings page — changes the password. The new password is verified
 * client-side (min 8 chars, confirmation match) and re-hashed server-side
 * (PUT /recruiter/me/password, bcrypt).
 */

import { useState } from "react";

import { changePassword } from "../../services/recruiterApi";

const inputCls =
  "w-full rounded-xl border border-gray-200 bg-white px-4 py-2.5 text-sm text-ink outline-none focus:border-brand focus:ring-2 focus:ring-brand/30";

export default function RecruiterSecuritySettings() {
  const [current, setCurrent] = useState("");
  const [next, setNext] = useState("");
  const [confirm, setConfirm] = useState("");
  const [status, setStatus] = useState({ type: "idle", msg: "" });

  const onSubmit = async (e) => {
    e.preventDefault();
    if (next.length < 8) {
      setStatus({ type: "error", msg: "New password must be at least 8 characters." });
      return;
    }
    if (next !== confirm) {
      setStatus({ type: "error", msg: "New password and confirmation do not match." });
      return;
    }
    setStatus({ type: "saving", msg: "" });
    try {
      await changePassword(current, next);
      setCurrent("");
      setNext("");
      setConfirm("");
      setStatus({ type: "ok", msg: "Password updated." });
    } catch (err) {
      const detail = err?.response?.data?.detail;
      setStatus({ type: "error", msg: typeof detail === "string" ? detail : "Could not change your password." });
    }
  };

  return (
    <form onSubmit={onSubmit} className="max-w-lg space-y-5">
      <div>
        <h3 className="text-lg font-bold text-ink">Change password</h3>
        <p className="text-sm text-muted">Use at least 8 characters. You'll stay logged in.</p>
      </div>

      <label className="block">
        <span className="mb-1.5 block text-sm font-semibold text-ink">Current password</span>
        <input type="password" required className={inputCls} value={current} onChange={(e) => setCurrent(e.target.value)} />
      </label>
      <label className="block">
        <span className="mb-1.5 block text-sm font-semibold text-ink">New password</span>
        <input type="password" required className={inputCls} value={next} onChange={(e) => setNext(e.target.value)} />
      </label>
      <label className="block">
        <span className="mb-1.5 block text-sm font-semibold text-ink">Confirm new password</span>
        <input type="password" required className={inputCls} value={confirm} onChange={(e) => setConfirm(e.target.value)} />
      </label>

      <div className="flex items-center gap-4">
        <button
          type="submit"
          disabled={status.type === "saving"}
          className="rounded-full bg-brand px-6 py-2.5 text-sm font-bold text-white shadow-md shadow-brand/20 transition hover:bg-brand-dark disabled:opacity-60"
        >
          {status.type === "saving" ? "Updating…" : "Update password"}
        </button>
        {status.type === "ok" && <span className="text-sm font-semibold text-accent">{status.msg}</span>}
        {status.type === "error" && <span className="text-sm font-semibold text-red-600">{status.msg}</span>}
      </div>
    </form>
  );
}
