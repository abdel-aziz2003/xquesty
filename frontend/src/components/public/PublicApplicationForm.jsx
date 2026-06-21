/*
 * src/components/public/PublicApplicationForm.jsx
 * ===============================================
 * MVC ROLE: VIEW (frontend) + inline CONTROLLER. The anonymous apply form on the
 * public job page (name, email, cover letter). Submits via publicApi; no account
 * needed.
 */

import { useState } from "react";

import { publicApply } from "../../services/publicApi";

export default function PublicApplicationForm({ slug }) {
  const [form, setForm] = useState({ name: "", email: "", cover_letter: "" });
  const [error, setError] = useState("");
  const [submitting, setSubmitting] = useState(false);
  const [done, setDone] = useState(false);

  const update = (e) => setForm({ ...form, [e.target.name]: e.target.value });

  const submit = async (e) => {
    e.preventDefault();
    setError("");
    if (!form.name.trim() || !form.email.trim()) {
      setError("Name and email are required.");
      return;
    }
    setSubmitting(true);
    try {
      await publicApply(slug, {
        name: form.name.trim(),
        email: form.email.trim(),
        cover_letter: form.cover_letter.trim() || undefined,
      });
      setDone(true);
    } catch (err) {
      const detail = err?.response?.data?.detail;
      setError(typeof detail === "string" ? detail : "Could not submit your application.");
    } finally {
      setSubmitting(false);
    }
  };

  if (done) {
    return (
      <div className="rounded-2xl border border-accent/30 bg-accent/5 p-8 text-center">
        <h3 className="text-lg font-bold text-ink">Application submitted 🎉</h3>
        <p className="mt-1 text-muted">Thanks for applying — the recruiter has received your application.</p>
      </div>
    );
  }

  return (
    <form onSubmit={submit} className="space-y-4">
      <h3 className="text-lg font-bold text-ink">Apply for this role</h3>
      <p className="text-sm text-muted">No account needed.</p>
      {error && <div className="rounded-lg border border-red-200 bg-red-50 px-4 py-2 text-sm text-red-600">{error}</div>}
      <div>
        <label htmlFor="name" className="mb-1 block text-sm font-medium text-ink">Full name *</label>
        <input id="name" name="name" value={form.name} onChange={update} maxLength={200}
          className="w-full rounded-lg border border-gray-300 px-3 py-2 outline-none focus:border-brand focus:ring-1 focus:ring-brand" />
      </div>
      <div>
        <label htmlFor="email" className="mb-1 block text-sm font-medium text-ink">Email *</label>
        <input id="email" name="email" type="email" value={form.email} onChange={update} maxLength={255}
          className="w-full rounded-lg border border-gray-300 px-3 py-2 outline-none focus:border-brand focus:ring-1 focus:ring-brand" />
      </div>
      <div>
        <label htmlFor="cover_letter" className="mb-1 block text-sm font-medium text-ink">Cover letter</label>
        <textarea id="cover_letter" name="cover_letter" rows={6} value={form.cover_letter} onChange={update} maxLength={5000}
          placeholder="Why are you a great fit?"
          className="w-full rounded-lg border border-gray-300 px-3 py-2 outline-none focus:border-brand focus:ring-1 focus:ring-brand" />
      </div>
      <button type="submit" disabled={submitting}
        className="w-full rounded-lg bg-brand px-6 py-2.5 font-bold text-white transition hover:bg-brand-dark disabled:opacity-60">
        {submitting ? "Submitting…" : "Submit application"}
      </button>
    </form>
  );
}
