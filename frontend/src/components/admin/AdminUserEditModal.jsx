/*
 * src/components/admin/AdminUserEditModal.jsx
 * ===========================================
 * MVC ROLE: VIEW + inline CONTROLLER. Modal to edit a (non-admin) user: name,
 * email, headline, status; reset password; and a confirmed delete (danger zone).
 */

import { useState } from "react";

import { IconClose } from "../dashboard/DashboardIcons";
import { Avatar } from "../dashboard/DashboardWidgets";
import { resolveAvatar } from "../../utils/avatars";
import {
  deleteUser, resetUserPassword, setUserStatus, updateUser,
} from "../../services/adminUsersApi";

const ROLE_BADGE = {
  candidate: "bg-brand/10 text-brand",
  recruiter: "bg-blue-50 text-blue-600",
};

export default function AdminUserEditModal({ user, onClose, onSaved }) {
  const [first, setFirst] = useState((user.full_name || "").split(" ")[0] || "");
  const [last, setLast] = useState((user.full_name || "").split(" ").slice(1).join(" ") || "");
  const [email, setEmail] = useState(user.email || "");
  const [headline, setHeadline] = useState(user.headline || "");
  const [active, setActive] = useState(user.is_active);
  const [pw, setPw] = useState("");
  const [pw2, setPw2] = useState("");
  const [busy, setBusy] = useState(false);
  const [err, setErr] = useState("");

  const save = async () => {
    setErr(""); setBusy(true);
    try {
      await updateUser(user.id, {
        email, first_name: first, last_name: last, headline, is_active: active,
      });
      onSaved?.();
      onClose();
    } catch (e) {
      setErr(e?.response?.data?.detail || "Could not save changes.");
    } finally {
      setBusy(false);
    }
  };

  const doResetPassword = async () => {
    setErr("");
    if (pw.length < 8) return setErr("Password must be at least 8 characters.");
    if (pw !== pw2) return setErr("Passwords do not match.");
    setBusy(true);
    try {
      await resetUserPassword(user.id, pw);
      setPw(""); setPw2("");
      setErr("");
      alert("Password reset.");
    } catch {
      setErr("Could not reset password.");
    } finally {
      setBusy(false);
    }
  };

  const toggleStatus = async () => {
    const next = !active;
    setActive(next);
    try {
      await setUserStatus(user.id, next);
      onSaved?.();
    } catch {
      setActive(!next);
    }
  };

  const doDelete = async () => {
    if (!window.confirm(`Delete ${user.email}? This permanently removes the user and their applications. This cannot be undone.`)) return;
    setBusy(true);
    try {
      await deleteUser(user.id);
      onSaved?.();
      onClose();
    } catch (e) {
      setErr(e?.response?.data?.detail || "Could not delete user.");
      setBusy(false);
    }
  };

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center p-4">
      <div className="absolute inset-0 bg-black/40" onClick={onClose} />
      <div className="relative z-10 max-h-[90vh] w-full max-w-lg overflow-y-auto rounded-2xl bg-white p-6 shadow-xl">
        <div className="mb-4 flex items-center justify-between">
          <h2 className="text-lg font-black text-ink">Edit user</h2>
          <button onClick={onClose} className="grid h-9 w-9 place-items-center rounded-lg text-muted hover:bg-surface">
            <IconClose className="h-5 w-5" />
          </button>
        </div>

        <div className="mb-5 flex items-center gap-3">
          <Avatar name={user.full_name || user.email} src={resolveAvatar({ avatarUrl: user.avatar_url, role: user.role, gender: user.gender })} size="h-12 w-12" />
          <div>
            <p className="font-bold text-ink">{user.full_name || "—"}</p>
            <div className="mt-0.5 flex items-center gap-2">
              <span className={`rounded-full px-2 py-0.5 text-[11px] font-bold capitalize ${ROLE_BADGE[user.role] || "bg-gray-100 text-muted"}`}>{user.role}</span>
              <span className={`rounded-full px-2 py-0.5 text-[10px] font-bold ${active ? "bg-accent/15 text-accent" : "bg-red-50 text-red-600"}`}>{active ? "Active" : "Disabled"}</span>
            </div>
          </div>
        </div>

        {err && <div className="mb-3 rounded-lg border border-red-200 bg-red-50 px-3 py-2 text-sm text-red-600">{err}</div>}

        <div className="grid grid-cols-1 gap-3 sm:grid-cols-2">
          <Field label="First name" value={first} onChange={setFirst} />
          <Field label="Last name" value={last} onChange={setLast} />
        </div>
        <Field label="Email" value={email} onChange={setEmail} className="mt-3" />
        <Field label="Headline" value={headline} onChange={setHeadline} className="mt-3" />

        <div className="mt-3 flex items-center justify-between rounded-xl bg-surface px-4 py-3">
          <span className="text-sm font-semibold text-ink">Status</span>
          <button onClick={toggleStatus} className={`rounded-lg border px-3 py-1.5 text-sm font-semibold ${active ? "border-red-200 text-red-600 hover:bg-red-50" : "border-accent/30 text-accent hover:bg-accent/5"}`}>
            {active ? "Disable" : "Enable"}
          </button>
        </div>

        <div className="mt-5 rounded-xl border border-gray-100 p-4">
          <h3 className="mb-2 text-sm font-bold text-ink">Reset password</h3>
          <div className="grid grid-cols-1 gap-3 sm:grid-cols-2">
            <Field label="New password" type="password" value={pw} onChange={setPw} />
            <Field label="Confirm" type="password" value={pw2} onChange={setPw2} />
          </div>
          <button onClick={doResetPassword} disabled={busy} className="mt-3 rounded-lg border border-brand/30 px-3 py-1.5 text-sm font-semibold text-brand hover:bg-brand/5">
            Reset password
          </button>
        </div>

        <div className="mt-5 rounded-xl border border-red-200 bg-red-50 p-4">
          <h3 className="text-sm font-bold text-red-700">Delete this account</h3>
          <p className="mt-1 text-xs text-red-600">This permanently removes the user and their applications. This cannot be undone.</p>
          <button onClick={doDelete} disabled={busy} className="mt-3 rounded-lg bg-red-600 px-3 py-1.5 text-sm font-bold text-white hover:bg-red-700">
            Delete user
          </button>
        </div>

        <div className="mt-6 flex justify-end gap-2">
          <button onClick={onClose} className="rounded-lg px-4 py-2 text-sm font-semibold text-muted hover:bg-surface">Cancel</button>
          <button onClick={save} disabled={busy} className="rounded-lg bg-brand px-4 py-2 text-sm font-bold text-white hover:bg-brand-dark disabled:opacity-60">
            {busy ? "Saving…" : "Save changes"}
          </button>
        </div>
      </div>
    </div>
  );
}

function Field({ label, value, onChange, type = "text", className = "" }) {
  return (
    <label className={`block ${className}`}>
      <span className="mb-1 block text-xs font-semibold text-muted">{label}</span>
      <input
        type={type}
        value={value}
        onChange={(e) => onChange(e.target.value)}
        className="w-full rounded-lg border border-gray-200 px-3 py-2 text-sm text-ink outline-none focus:border-brand focus:ring-2 focus:ring-brand/30"
      />
    </label>
  );
}
