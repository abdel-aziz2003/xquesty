/*
 * src/components/candidate/CandidateProfileSettings.jsx
 * ====================================================
 * MVC ROLE: VIEW + inline CONTROLLER (frontend). The "My Profile" tab of the
 * candidate settings page. Edits the profile fields (full name, headline, phone,
 * location, country, gender, bio) and the profile image (via AvatarUpload).
 *
 * Save flow: if a new image was picked it is uploaded first (POST /me/avatar),
 * then the text fields are saved (PUT /me). The single "Full name" input is
 * split into first/last names for the API.
 */

import { useState } from "react";

import { resolveAvatarUrl, updateMe, uploadAvatar } from "../../services/candidateApi";
import AvatarUpload from "./AvatarUpload";

const GENDERS = [
  { value: "", label: "Prefer not to say" },
  { value: "male", label: "Male" },
  { value: "female", label: "Female" },
  { value: "other", label: "Other" },
];

function fallbackFor(gender) {
  if (gender === "male") return "/avatars/candidate-male.svg";
  if (gender === "female") return "/avatars/candidate-female.svg";
  return "/avatars/candidate-generic.svg";
}

function Field({ label, children }) {
  return (
    <label className="block">
      <span className="mb-1.5 block text-sm font-semibold text-ink">{label}</span>
      {children}
    </label>
  );
}

const inputCls =
  "w-full rounded-xl border border-gray-200 bg-white px-4 py-2.5 text-sm text-ink outline-none focus:border-brand focus:ring-2 focus:ring-brand/30";

export default function CandidateProfileSettings({ me, onRefresh }) {
  const [form, setForm] = useState({
    full_name: me?.full_name || "",
    headline: me?.headline || "",
    phone: me?.phone || "",
    city: me?.city || "",
    country: me?.country || "",
    gender: me?.gender || "",
    bio: me?.bio || "",
  });
  const [file, setFile] = useState(null);
  const [status, setStatus] = useState({ type: "idle", msg: "" });

  const set = (k) => (e) => setForm((f) => ({ ...f, [k]: e.target.value }));

  const onSubmit = async (e) => {
    e.preventDefault();
    setStatus({ type: "saving", msg: "" });
    try {
      // 1) Upload the new image first (if any), so the saved profile points at it.
      if (file) await uploadAvatar(file);

      // 2) Split the single "Full name" into first/last for the API.
      const name = form.full_name.trim();
      const [first, ...rest] = name.split(/\s+/);
      const payload = {
        first_name: first || undefined,
        last_name: rest.join(" ") || first || undefined,
        headline: form.headline,
        phone: form.phone,
        city: form.city,
        country: form.country,
        gender: form.gender,
        bio: form.bio,
      };
      await updateMe(payload);
      setFile(null);
      setStatus({ type: "ok", msg: "Profile saved." });
      onRefresh?.();
    } catch (err) {
      const detail = err?.response?.data?.detail;
      setStatus({ type: "error", msg: typeof detail === "string" ? detail : "Could not save your profile." });
    }
  };

  return (
    <form onSubmit={onSubmit} className="space-y-6">
      <div>
        <h3 className="text-lg font-bold text-ink">Profile picture</h3>
        <p className="mb-4 text-sm text-muted">Upload a photo so recruiters recognise you.</p>
        <AvatarUpload
          currentUrl={resolveAvatarUrl(me?.profile_picture_url)}
          fallbackUrl={fallbackFor(form.gender)}
          onFile={setFile}
          busy={status.type === "saving"}
        />
      </div>

      <div className="grid grid-cols-1 gap-4 sm:grid-cols-2">
        <Field label="Full name">
          <input className={inputCls} value={form.full_name} onChange={set("full_name")} placeholder="Jane Doe" />
        </Field>
        <Field label="Headline">
          <input className={inputCls} value={form.headline} onChange={set("headline")} placeholder="Frontend Developer" />
        </Field>
        <Field label="Phone">
          <input className={inputCls} value={form.phone} onChange={set("phone")} placeholder="+212 600-000000" />
        </Field>
        <Field label="Location (city)">
          <input className={inputCls} value={form.city} onChange={set("city")} placeholder="Casablanca" />
        </Field>
        <Field label="Country">
          <input className={inputCls} value={form.country} onChange={set("country")} placeholder="Morocco" />
        </Field>
        <Field label="Gender">
          <select className={inputCls} value={form.gender} onChange={set("gender")}>
            {GENDERS.map((g) => (
              <option key={g.value} value={g.value}>{g.label}</option>
            ))}
          </select>
        </Field>
      </div>

      <Field label="Bio">
        <textarea
          className={`${inputCls} min-h-[120px] resize-y`}
          value={form.bio}
          onChange={set("bio")}
          placeholder="Tell recruiters about your experience and what you're looking for…"
        />
      </Field>

      <div className="flex items-center gap-4">
        <button
          type="submit"
          disabled={status.type === "saving"}
          className="rounded-full bg-brand px-6 py-2.5 text-sm font-bold text-white shadow-md shadow-brand/20 transition hover:bg-brand-dark disabled:opacity-60"
        >
          {status.type === "saving" ? "Saving…" : "Save changes"}
        </button>
        {status.type === "ok" && <span className="text-sm font-semibold text-accent">{status.msg}</span>}
        {status.type === "error" && <span className="text-sm font-semibold text-red-600">{status.msg}</span>}
      </div>
    </form>
  );
}
