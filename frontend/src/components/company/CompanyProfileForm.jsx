/*
 * src/components/company/CompanyProfileForm.jsx
 * =============================================
 * MVC ROLE: VIEW (frontend) with an inline CONTROLLER handler. The JSX is the
 * View — a controlled form for every company-profile field. validate()/
 * handleSubmit is Controller logic: it captures the submit event, runs
 * client-side validation, and delegates persistence to the onSave prop (wired
 * by the page to the companyApi Model).
 *
 * Client-side validation MIRRORS the server rules (SPRINT_ARCHITECTURE.md §7);
 * the server re-validates regardless — these checks are for fast UX, not trust.
 */

import { useState } from "react";

const EMPTY = {
  company_name: "",
  industry: "",
  website: "",
  location: "",
  company_size: "",
  description: "",
  logo_url: "",
  linkedin_url: "",
};

// Mirrors URL_RE / COMPANY_SIZES in backend/app/schemas/company.py
const URL_RE = /^https?:\/\//i;
const COMPANY_SIZES = ["1-10", "11-50", "51-200", "201-500", "501-1000", "1000+"];
const MAX = {
  company_name: 200,
  industry: 100,
  website: 500,
  location: 200,
  company_size: 50,
  description: 5000,
  logo_url: 500,
  linkedin_url: 500,
};

export default function CompanyProfileForm({ initial, onSave, mode, onCancel }) {
  const [form, setForm] = useState(() => ({
    ...EMPTY,
    ...Object.fromEntries(
      Object.keys(EMPTY).map((k) => [k, initial?.[k] ?? ""])
    ),
  }));
  const [errors, setErrors] = useState({});
  const [serverError, setServerError] = useState("");
  const [submitting, setSubmitting] = useState(false);

  const update = (e) => setForm({ ...form, [e.target.name]: e.target.value });

  const validate = () => {
    const errs = {};
    if (!form.company_name.trim()) errs.company_name = "Company name is required.";
    for (const f of ["website", "logo_url", "linkedin_url"]) {
      if (form[f] && !URL_RE.test(form[f]))
        errs[f] = "Must be an http(s) URL (start with http:// or https://).";
    }
    if (form.company_size && !COMPANY_SIZES.includes(form.company_size))
      errs.company_size = "Pick a valid company size.";
    for (const [field, limit] of Object.entries(MAX)) {
      if (form[field] && form[field].length > limit)
        errs[field] = `Must be ${limit} characters or fewer.`;
    }
    return errs;
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    setServerError("");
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
    } catch (err) {
      const detail = err?.response?.data?.detail;
      setServerError(
        typeof detail === "string"
          ? detail
          : Array.isArray(detail) && detail[0]?.msg
          ? detail.map((d) => d.msg).join(" ")
          : "Could not save your company. Please try again."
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
          rows={5}
          value={form[name]}
          onChange={update}
          maxLength={MAX[name]}
          placeholder={opts.placeholder}
          className="w-full rounded-lg border border-gray-300 px-3 py-2 outline-none focus:border-brand focus:ring-1 focus:ring-brand"
        />
      ) : opts.select ? (
        <select
          id={name}
          name={name}
          value={form[name]}
          onChange={update}
          className="w-full rounded-lg border border-gray-300 bg-white px-3 py-2 outline-none focus:border-brand focus:ring-1 focus:ring-brand"
        >
          <option value="">Select…</option>
          {COMPANY_SIZES.map((s) => (
            <option key={s} value={s}>
              {s} employees
            </option>
          ))}
        </select>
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
      {errors[name] && <p className="mt-1 text-xs text-red-600">{errors[name]}</p>}
    </div>
  );

  return (
    <form onSubmit={handleSubmit} className="space-y-5" noValidate>
      {serverError && (
        <div className="rounded-lg border border-red-200 bg-red-50 px-4 py-2 text-sm text-red-600">
          {serverError}
        </div>
      )}

      {field("company_name", "Company name", { required: true, placeholder: "Acme Corp" })}

      <div className="grid gap-5 sm:grid-cols-2">
        {field("industry", "Industry", { placeholder: "Technology · Software" })}
        {field("location", "Location", { placeholder: "San Francisco, CA" })}
        {field("website", "Website", { placeholder: "https://acme.com" })}
        {field("company_size", "Company size", { select: true })}
        {field("logo_url", "Logo URL", { placeholder: "https://…/logo.png" })}
        {field("linkedin_url", "LinkedIn URL", { placeholder: "https://linkedin.com/company/acme" })}
      </div>

      {field("description", "About the company", {
        textarea: true,
        placeholder: "What your company does, mission, culture…",
      })}

      <div className="flex flex-wrap gap-3">
        <button
          type="submit"
          disabled={submitting}
          className="rounded-lg bg-brand px-5 py-2.5 font-semibold text-white transition hover:bg-brand-dark disabled:opacity-60"
        >
          {submitting ? "Saving…" : mode === "create" ? "Create company" : "Save changes"}
        </button>
        {onCancel && (
          <button
            type="button"
            onClick={onCancel}
            className="rounded-lg border border-gray-300 px-5 py-2.5 font-semibold text-ink transition hover:bg-surface"
          >
            Cancel
          </button>
        )}
      </div>
    </form>
  );
}
