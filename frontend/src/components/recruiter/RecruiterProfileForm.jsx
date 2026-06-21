/*
 * src/components/recruiter/RecruiterProfileForm.jsx
 * =================================================
 * MVC ROLE: VIEW (frontend) with an inline CONTROLLER handler. The JSX is the
 * View — a controlled form for every recruiter-profile field. validate()/
 * handleSubmit is Controller logic: it captures the submit event, runs
 * client-side validation, and delegates persistence to the onSave prop (wired
 * by the page to the recruiterApi Model).
 *
 * Client-side validation MIRRORS the server rules (SPRINT_ARCHITECTURE.md §7);
 * the server re-validates regardless — these checks are for fast UX, not trust.
 */

import { useState } from "react";

const EMPTY = {
  first_name: "",
  last_name: "",
  phone: "",
  position: "",
  department: "",
  bio: "",
};

// Mirrors PHONE_RE in backend/app/schemas/recruiter.py
const PHONE_RE = /^[+]?[0-9 ()-]{7,20}$/;
const MAX = {
  first_name: 100,
  last_name: 100,
  phone: 20,
  position: 150,
  department: 150,
  bio: 2000,
};

export default function RecruiterProfileForm({ initial, onSave, mode }) {
  const [form, setForm] = useState(() => ({
    ...EMPTY,
    ...Object.fromEntries(
      Object.keys(EMPTY).map((k) => [k, initial?.[k] ?? ""])
    ),
  }));
  const [errors, setErrors] = useState({});
  const [serverError, setServerError] = useState("");
  const [submitting, setSubmitting] = useState(false);
  const [saved, setSaved] = useState(false);

  const update = (e) => {
    setForm({ ...form, [e.target.name]: e.target.value });
    setSaved(false);
  };

  const validate = () => {
    const errs = {};
    if (!form.first_name.trim()) errs.first_name = "First name is required.";
    if (!form.last_name.trim()) errs.last_name = "Last name is required.";
    if (form.phone && !PHONE_RE.test(form.phone))
      errs.phone = "Use 7-20 digits, optionally with +, spaces, dashes or ().";
    for (const [field, limit] of Object.entries(MAX)) {
      if (form[field] && form[field].length > limit)
        errs[field] = `Must be ${limit} characters or fewer.`;
    }
    return errs;
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    setServerError("");
    setSaved(false);
    const errs = validate();
    setErrors(errs);
    if (Object.keys(errs).length > 0) return;

    const payload = {};
    for (const [k, v] of Object.entries(form)) {
      const trimmed = typeof v === "string" ? v.trim() : v;
      if (trimmed !== "") payload[k] = trimmed;
    }

    setSubmitting(true);
    try {
      await onSave(payload);
      setSaved(true);
    } catch (err) {
      const detail = err?.response?.data?.detail;
      setServerError(
        typeof detail === "string"
          ? detail
          : Array.isArray(detail) && detail[0]?.msg
          ? detail.map((d) => d.msg).join(" ")
          : "Could not save your profile. Please try again."
      );
    } finally {
      setSubmitting(false);
    }
  };

  const field = (name, label, opts = {}) => (
    <div>
      <label htmlFor={name} className="mb-1 block text-sm font-medium text-ink">
        {label}
        {opts.required && <span className="text-red-500"> *</span>}
      </label>
      {opts.textarea ? (
        <textarea
          id={name}
          name={name}
          rows={4}
          value={form[name]}
          onChange={update}
          maxLength={MAX[name]}
          placeholder={opts.placeholder}
          className="w-full rounded-lg border border-gray-300 px-3 py-2 outline-none focus:border-brand focus:ring-1 focus:ring-brand"
        />
      ) : (
        <input
          id={name}
          name={name}
          type={opts.type || "text"}
          value={form[name]}
          onChange={update}
          maxLength={MAX[name]}
          placeholder={opts.placeholder}
          className="w-full rounded-lg border border-gray-300 px-3 py-2 outline-none focus:border-brand focus:ring-1 focus:ring-brand"
        />
      )}
      {errors[name] && (
        <p className="mt-1 text-xs text-red-600">{errors[name]}</p>
      )}
    </div>
  );

  return (
    <form onSubmit={handleSubmit} className="space-y-5" noValidate>
      {serverError && (
        <div className="rounded-lg border border-red-200 bg-red-50 px-4 py-2 text-sm text-red-600">
          {serverError}
        </div>
      )}
      {saved && !serverError && (
        <div className="rounded-lg border border-emerald-200 bg-emerald-50 px-4 py-2 text-sm text-emerald-700">
          Profile saved.
        </div>
      )}

      <div className="grid gap-5 sm:grid-cols-2">
        {field("first_name", "First name", { required: true })}
        {field("last_name", "Last name", { required: true })}
        {field("phone", "Phone", { placeholder: "+212 600-000000" })}
        {field("position", "Position", { placeholder: "Senior Technical Recruiter" })}
        {field("department", "Department", { placeholder: "Engineering" })}
      </div>

      {field("bio", "Bio", {
        textarea: true,
        placeholder: "A short summary about you and your hiring focus…",
      })}

      <button
        type="submit"
        disabled={submitting}
        className="w-full rounded-lg bg-brand px-5 py-2.5 font-semibold text-white transition hover:bg-brand-dark disabled:opacity-60 sm:w-auto"
      >
        {submitting
          ? "Saving…"
          : mode === "create"
          ? "Create profile"
          : "Save changes"}
      </button>
    </form>
  );
}
