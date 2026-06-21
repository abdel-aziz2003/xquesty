/*
 * src/pages/JobOfferForm.jsx
 * ==========================
 * MVC ROLE: VIEW (frontend) + inline CONTROLLER. Create/Edit job offer form in
 * the recruiter shell. On mount, edit mode loads the job; submit routes to
 * create (POST) or update (PUT). Client-side validation mirrors the server.
 * Matches the approved Stitch "Create Job Offer" design.
 */

import { useEffect, useState } from "react";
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
import { createJob, getJob, updateJob } from "../services/jobApi";

const EMPLOYMENT_TYPES = ["Full-time", "Part-time", "Contract", "Internship"];
const EXPERIENCE_LEVELS = ["Junior", "Mid", "Senior", "Lead"];
const STATUSES = ["draft", "open", "closed"];

const EMPTY = {
  title: "",
  description: "",
  location: "",
  employment_type: "",
  experience_level: "",
  salary_min: "",
  salary_max: "",
  required_skills: "",
  status: "draft",
};

export default function JobOfferForm() {
  const { id } = useParams();
  const editing = Boolean(id);
  const { user } = useAuth();
  const navigate = useNavigate();
  const go = makeGo(navigate);

  const [form, setForm] = useState(EMPTY);
  const [errors, setErrors] = useState({});
  const [serverError, setServerError] = useState("");
  const [submitting, setSubmitting] = useState(false);
  const [loading, setLoading] = useState(editing);

  useEffect(() => {
    if (!editing) return;
    let active = true;
    getJob(id)
      .then((j) => {
        if (!active) return;
        setForm({
          ...EMPTY,
          ...j,
          salary_min: j.salary_min ?? "",
          salary_max: j.salary_max ?? "",
          required_skills: Array.isArray(j.required_skills) ? j.required_skills.join(", ") : "",
        });
        setLoading(false);
      })
      .catch(() => active && (setServerError("Could not load this job."), setLoading(false)));
    return () => {
      active = false;
    };
  }, [editing, id]);

  const update = (e) => setForm({ ...form, [e.target.name]: e.target.value });

  const validate = () => {
    const errs = {};
    if (!form.title.trim()) errs.title = "Job title is required.";
    if (form.employment_type && !EMPLOYMENT_TYPES.includes(form.employment_type))
      errs.employment_type = "Pick a valid type.";
    if (form.experience_level && !EXPERIENCE_LEVELS.includes(form.experience_level))
      errs.experience_level = "Pick a valid level.";
    for (const f of ["salary_min", "salary_max"]) {
      if (form[f] !== "" && (isNaN(Number(form[f])) || Number(form[f]) < 0))
        errs[f] = "Must be a positive number.";
    }
    if (form.salary_min && form.salary_max && Number(form.salary_max) < Number(form.salary_min))
      errs.salary_max = "Max must be ≥ min.";
    return errs;
  };

  const submit = async (statusOverride) => {
    setServerError("");
    const errs = validate();
    setErrors(errs);
    if (Object.keys(errs).length > 0) return;

    const payload = {
      title: form.title.trim(),
      status: statusOverride || form.status || "draft",
    };
    if (form.description.trim()) payload.description = form.description.trim();
    if (form.location.trim()) payload.location = form.location.trim();
    if (form.employment_type) payload.employment_type = form.employment_type;
    if (form.experience_level) payload.experience_level = form.experience_level;
    if (form.salary_min !== "") payload.salary_min = Number(form.salary_min);
    if (form.salary_max !== "") payload.salary_max = Number(form.salary_max);
    const skills = form.required_skills
      .split(",")
      .map((s) => s.trim())
      .filter(Boolean);
    if (skills.length) payload.required_skills = skills;

    setSubmitting(true);
    try {
      const saved = editing ? await updateJob(id, payload) : await createJob(payload);
      navigate(`/jobs/${saved.id}`);
    } catch (err) {
      const detail = err?.response?.data?.detail;
      setServerError(
        typeof detail === "string"
          ? detail
          : Array.isArray(detail) && detail[0]?.msg
          ? detail.map((d) => d.msg).join(" ")
          : "Could not save the job. Please try again."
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
        <textarea id={name} name={name} rows={6} value={form[name]} onChange={update} placeholder={opts.placeholder}
          className="w-full rounded-lg border border-gray-300 px-3 py-2 outline-none focus:border-brand focus:ring-1 focus:ring-brand" />
      ) : opts.options ? (
        <select id={name} name={name} value={form[name]} onChange={update}
          className="w-full rounded-lg border border-gray-300 bg-white px-3 py-2 outline-none focus:border-brand focus:ring-1 focus:ring-brand">
          <option value="">Select…</option>
          {opts.options.map((o) => <option key={o} value={o}>{opts.cap ? o[0].toUpperCase() + o.slice(1) : o}</option>)}
        </select>
      ) : (
        <input id={name} name={name} type={opts.type || "text"} value={form[name]} onChange={update} placeholder={opts.placeholder}
          className="w-full rounded-lg border border-gray-300 px-3 py-2 outline-none focus:border-brand focus:ring-1 focus:ring-brand" />
      )}
      {errors[name] && <p className="mt-1 text-xs text-red-600">{errors[name]}</p>}
    </div>
  );

  return (
    <DashboardLayout
      title={editing ? "Edit Job" : "New Job"}
      subtitle="Recruiter"
      searchPlaceholder="Search jobs…"
      nav={recruiterNav("jobs")}
      mobileNav={recruiterMobileNav("jobs")}
      sidebarCta={{ label: "Post a Job", onClick: () => navigate("/jobs/new") }}
      user={{ name: user?.email?.split("@")[0] || "Recruiter", roleLabel: "Recruiter" }}
      onNavigate={(item) => go(item.key)}
      profileMenu={<RecruiterProfileDropdown />}
    >
      <div className="max-w-3xl">
        <h1 className="text-2xl font-black text-ink">{editing ? "Edit job offer" : "Create a job offer"}</h1>
        <p className="mt-1 text-muted">The job will belong to your company. Future applicants apply to it.</p>

        <Card className="mt-6 p-6 sm:p-8">
          {loading ? (
            <p className="text-muted">Loading…</p>
          ) : (
            <form onSubmit={(e) => { e.preventDefault(); submit(); }} className="space-y-5" noValidate>
              {serverError && (
                <div className="rounded-lg border border-red-200 bg-red-50 px-4 py-2 text-sm text-red-600">{serverError}</div>
              )}
              {field("title", "Job title", { required: true, placeholder: "Senior Backend Engineer" })}
              {field("description", "Description", { textarea: true, placeholder: "Role, responsibilities, requirements…" })}
              <div className="grid gap-5 sm:grid-cols-2">
                {field("location", "Location", { placeholder: "San Francisco, CA or Remote" })}
                {field("employment_type", "Employment type", { options: EMPLOYMENT_TYPES })}
                {field("experience_level", "Experience level", { options: EXPERIENCE_LEVELS })}
                {field("status", "Status", { options: STATUSES, cap: true })}
                {field("salary_min", "Salary min", { type: "number", placeholder: "140000" })}
                {field("salary_max", "Salary max", { type: "number", placeholder: "180000" })}
              </div>
              {field("required_skills", "Required skills (comma-separated)", { placeholder: "Python, FastAPI, PostgreSQL" })}

              <div className="flex flex-wrap gap-3">
                <button type="button" onClick={() => submit("open")} disabled={submitting}
                  className="rounded-lg bg-brand px-5 py-2.5 font-semibold text-white transition hover:bg-brand-dark disabled:opacity-60">
                  {submitting ? "Saving…" : "Publish job"}
                </button>
                <button type="button" onClick={() => submit("draft")} disabled={submitting}
                  className="rounded-lg border border-gray-300 px-5 py-2.5 font-semibold text-ink transition hover:bg-surface disabled:opacity-60">
                  Save as draft
                </button>
              </div>
            </form>
          )}
        </Card>
      </div>
    </DashboardLayout>
  );
}
