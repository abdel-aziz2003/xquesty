/*
 * src/pages/admin/AdminProfilePage.jsx
 * ====================================
 * MVC ROLE: VIEW + inline CONTROLLER. Settings → My Profile: avatar upload
 * (file + drag/drop + preview, fallback avatar) and profile fields.
 */

import { useEffect, useState } from "react";

import AdminSettingsLayout from "../../components/admin/AdminSettingsLayout";
import AvatarUpload from "../../components/admin/AvatarUpload";
import { Card } from "../../components/dashboard/DashboardWidgets";
import { resolveAvatar } from "../../utils/avatars";
import { getMyProfile, updateMyProfile, uploadMyAvatar } from "../../services/adminProfileApi";

export default function AdminProfilePage() {
  const [profile, setProfile] = useState(null);
  const [fullName, setFullName] = useState("");
  const [email, setEmail] = useState("");
  const [gender, setGender] = useState("");
  const [phone, setPhone] = useState("");
  const [msg, setMsg] = useState("");
  const [err, setErr] = useState("");
  const [busy, setBusy] = useState(false);

  const apply = (p) => {
    setProfile(p);
    setFullName(p.full_name || "");
    setEmail(p.email || "");
    setGender(p.gender || "");
    setPhone(p.phone || "");
  };

  useEffect(() => { getMyProfile().then(apply).catch(() => {}); }, []);

  const save = async () => {
    setMsg(""); setErr(""); setBusy(true);
    try {
      const p = await updateMyProfile({ full_name: fullName, email, gender, phone });
      apply(p);
      setMsg("Profile saved.");
    } catch (e) {
      setErr(e?.response?.data?.detail || "Could not save profile.");
    } finally {
      setBusy(false);
    }
  };

  const onAvatar = async (file) => {
    const p = await uploadMyAvatar(file);
    apply(p);
    setMsg("Avatar updated.");
  };

  return (
    <AdminSettingsLayout active="profile" title="My Profile">
      <h1 className="mb-6 text-2xl font-black text-ink">My Profile</h1>

      {msg && <div className="mb-4 rounded-lg border border-accent/30 bg-accent/10 px-4 py-2 text-sm text-accent">{msg}</div>}
      {err && <div className="mb-4 rounded-lg border border-red-200 bg-red-50 px-4 py-2 text-sm text-red-600">{err}</div>}

      <Card className="mb-6 p-6">
        <h2 className="mb-4 text-lg font-bold text-ink">Profile picture</h2>
        <AvatarUpload
          currentSrc={resolveAvatar({ avatarUrl: profile?.avatar_url, role: "admin", gender })}
          name={fullName || email}
          onUpload={onAvatar}
        />
      </Card>

      <Card className="p-6">
        <h2 className="mb-4 text-lg font-bold text-ink">Details</h2>
        <div className="grid grid-cols-1 gap-4 sm:grid-cols-2">
          <Field label="Full name" value={fullName} onChange={setFullName} />
          <Field label="Email" value={email} onChange={setEmail} />
          <label className="block">
            <span className="mb-1 block text-xs font-semibold text-muted">Gender (for fallback avatar)</span>
            <select value={gender} onChange={(e) => setGender(e.target.value)}
              className="w-full rounded-lg border border-gray-200 px-3 py-2 text-sm text-ink outline-none focus:border-brand focus:ring-2 focus:ring-brand/30">
              <option value="">—</option>
              <option value="male">Male</option>
              <option value="female">Female</option>
              <option value="other">Other</option>
            </select>
          </label>
          <Field label="Phone" value={phone} onChange={setPhone} />
        </div>
        <button onClick={save} disabled={busy} className="mt-5 rounded-lg bg-brand px-5 py-2 text-sm font-bold text-white hover:bg-brand-dark disabled:opacity-60">
          {busy ? "Saving…" : "Save changes"}
        </button>
      </Card>
    </AdminSettingsLayout>
  );
}

function Field({ label, value, onChange }) {
  return (
    <label className="block">
      <span className="mb-1 block text-xs font-semibold text-muted">{label}</span>
      <input value={value} onChange={(e) => onChange(e.target.value)}
        className="w-full rounded-lg border border-gray-200 px-3 py-2 text-sm text-ink outline-none focus:border-brand focus:ring-2 focus:ring-brand/30" />
    </label>
  );
}
