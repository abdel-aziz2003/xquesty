/*
 * src/pages/ScheduleInterview.jsx
 * ===============================
 * MVC ROLE: VIEW (frontend) + inline CONTROLLER. Recruiter form to schedule an
 * interview for an application. Route /applications/:appId/schedule-interview.
 */

import { useState } from "react";
import { useNavigate, useParams } from "react-router-dom";

import { useAuth } from "../context/AuthContext";
import DashboardLayout from "../components/dashboard/DashboardLayout";
import RecruiterProfileDropdown from "../components/dashboard/RecruiterProfileDropdown";
import { Card } from "../components/dashboard/DashboardWidgets";
import {
  makeGo,
  recruiterMobileNav,
  recruiterNav,
} from "../components/dashboard/recruiterChrome";
import { scheduleInterview } from "../services/interviewApi";

const MODES = ["remote", "onsite", "phone"];

export default function ScheduleInterview() {
  const { appId } = useParams();
  const { user } = useAuth();
  const navigate = useNavigate();
  const go = makeGo(navigate);

  const [form, setForm] = useState({ scheduled_at: "", mode: "remote", location_or_link: "", notes: "" });
  const [error, setError] = useState("");
  const [submitting, setSubmitting] = useState(false);

  const update = (e) => setForm({ ...form, [e.target.name]: e.target.value });

  const submit = async (e) => {
    e.preventDefault();
    setError("");
    if (!form.scheduled_at) {
      setError("Please pick a date & time.");
      return;
    }
    setSubmitting(true);
    try {
      await scheduleInterview({
        application_id: appId,
        scheduled_at: `${form.scheduled_at}:00`,
        mode: form.mode,
        location_or_link: form.location_or_link.trim() || undefined,
        notes: form.notes.trim() || undefined,
      });
      navigate("/interviews");
    } catch (err) {
      const detail = err?.response?.data?.detail;
      setError(typeof detail === "string" ? detail : "Could not schedule the interview.");
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <DashboardLayout
      title="Schedule Interview"
      subtitle="Recruiter"
      searchPlaceholder="Search…"
      nav={recruiterNav("interviews")}
      mobileNav={recruiterMobileNav("interviews")}
      sidebarCta={{ label: "Post a Job", onClick: () => navigate("/jobs/new") }}
      user={{ name: user?.email?.split("@")[0] || "Recruiter", roleLabel: "Recruiter" }}
      onNavigate={(item) => go(item.key)}
      profileMenu={<RecruiterProfileDropdown />}
    >
      <button onClick={() => navigate(-1)} className="mb-4 text-sm font-semibold text-brand hover:underline">← Back</button>

      <div className="max-w-2xl">
        <h1 className="text-2xl font-black text-ink">Schedule an interview</h1>
        <p className="mt-1 text-muted">Set a time and how you'll meet the candidate.</p>
        <Card className="mt-6 p-6 sm:p-8">
          <form onSubmit={submit} className="space-y-5">
            {error && <div className="rounded-lg border border-red-200 bg-red-50 px-4 py-2 text-sm text-red-600">{error}</div>}
            <div>
              <label htmlFor="scheduled_at" className="mb-1 block text-sm font-medium text-ink">Date &amp; time *</label>
              <input id="scheduled_at" name="scheduled_at" type="datetime-local" value={form.scheduled_at} onChange={update}
                className="w-full rounded-lg border border-gray-300 px-3 py-2 outline-none focus:border-brand focus:ring-1 focus:ring-brand" />
            </div>
            <div>
              <label htmlFor="mode" className="mb-1 block text-sm font-medium text-ink">Mode</label>
              <select id="mode" name="mode" value={form.mode} onChange={update}
                className="w-full rounded-lg border border-gray-300 bg-white px-3 py-2 capitalize outline-none focus:border-brand focus:ring-1 focus:ring-brand">
                {MODES.map((m) => <option key={m} value={m}>{m}</option>)}
              </select>
            </div>
            <div>
              <label htmlFor="location_or_link" className="mb-1 block text-sm font-medium text-ink">Location or meeting link</label>
              <input id="location_or_link" name="location_or_link" value={form.location_or_link} onChange={update}
                placeholder="https://meet… or office address"
                className="w-full rounded-lg border border-gray-300 px-3 py-2 outline-none focus:border-brand focus:ring-1 focus:ring-brand" />
            </div>
            <div>
              <label htmlFor="notes" className="mb-1 block text-sm font-medium text-ink">Notes</label>
              <textarea id="notes" name="notes" rows={4} value={form.notes} onChange={update}
                className="w-full rounded-lg border border-gray-300 px-3 py-2 outline-none focus:border-brand focus:ring-1 focus:ring-brand" />
            </div>
            <div className="flex gap-3">
              <button type="submit" disabled={submitting}
                className="rounded-lg bg-brand px-6 py-2.5 font-semibold text-white transition hover:bg-brand-dark disabled:opacity-60">
                {submitting ? "Scheduling…" : "Schedule interview"}
              </button>
              <button type="button" onClick={() => navigate(-1)}
                className="rounded-lg border border-gray-300 px-6 py-2.5 font-semibold text-ink hover:bg-surface">
                Cancel
              </button>
            </div>
          </form>
        </Card>
      </div>
    </DashboardLayout>
  );
}
