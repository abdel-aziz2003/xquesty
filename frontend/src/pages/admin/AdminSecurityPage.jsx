/*
 * src/pages/admin/AdminSecurityPage.jsx
 * =====================================
 * MVC ROLE: VIEW + inline CONTROLLER. Settings → Security: change the admin's
 * OWN password (verify current → set new). Hashed server-side.
 */

import { useState } from "react";

import AdminSettingsLayout from "../../components/admin/AdminSettingsLayout";
import { Card } from "../../components/dashboard/DashboardWidgets";
import { changeMyPassword } from "../../services/adminProfileApi";

export default function AdminSecurityPage() {
  const [current, setCurrent] = useState("");
  const [next, setNext] = useState("");
  const [confirm, setConfirm] = useState("");
  const [msg, setMsg] = useState("");
  const [err, setErr] = useState("");
  const [busy, setBusy] = useState(false);

  const submit = async () => {
    setMsg(""); setErr("");
    if (next.length < 8) return setErr("New password must be at least 8 characters.");
    if (next !== confirm) return setErr("Passwords do not match.");
    setBusy(true);
    try {
      await changeMyPassword(current, next);
      setCurrent(""); setNext(""); setConfirm("");
      setMsg("Password changed.");
    } catch (e) {
      setErr(e?.response?.data?.detail || "Could not change password.");
    } finally {
      setBusy(false);
    }
  };

  return (
    <AdminSettingsLayout active="security" title="Security">
      <h1 className="mb-6 text-2xl font-black text-ink">Security</h1>

      {msg && <div className="mb-4 rounded-lg border border-accent/30 bg-accent/10 px-4 py-2 text-sm text-accent">{msg}</div>}
      {err && <div className="mb-4 rounded-lg border border-red-200 bg-red-50 px-4 py-2 text-sm text-red-600">{err}</div>}

      <Card className="max-w-lg p-6">
        <h2 className="mb-4 text-lg font-bold text-ink">Change password</h2>
        <div className="space-y-3">
          <Field label="Current password" value={current} onChange={setCurrent} />
          <Field label="New password" value={next} onChange={setNext} />
          <Field label="Confirm new password" value={confirm} onChange={setConfirm} />
        </div>
        <button onClick={submit} disabled={busy} className="mt-5 rounded-lg bg-brand px-5 py-2 text-sm font-bold text-white hover:bg-brand-dark disabled:opacity-60">
          {busy ? "Saving…" : "Update password"}
        </button>
      </Card>
    </AdminSettingsLayout>
  );
}

function Field({ label, value, onChange }) {
  return (
    <label className="block">
      <span className="mb-1 block text-xs font-semibold text-muted">{label}</span>
      <input type="password" value={value} onChange={(e) => onChange(e.target.value)}
        className="w-full rounded-lg border border-gray-200 px-3 py-2 text-sm text-ink outline-none focus:border-brand focus:ring-2 focus:ring-brand/30" />
    </label>
  );
}
