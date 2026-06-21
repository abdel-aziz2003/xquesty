/*
 * AIMatchingSection.jsx
 * =====================
 * Explains the matching engine in plain language, with a simple visual of a
 * CV and a Job feeding into a match score. All drawn with CSS/JSX — no images.
 */

import { Icon, IconArrowRight } from "./Icons";

export default function AIMatchingSection() {
  return (
    <section className="py-20">
      <div className="mx-auto grid max-w-6xl items-center gap-12 px-6 md:grid-cols-2">
        {/* Explanation */}
        <div>
          <span className="text-sm font-semibold uppercase tracking-wide text-brand">AI matching engine</span>
          <h2 className="mt-3 text-3xl font-bold text-ink md:text-4xl">Fit, measured — not guessed</h2>
          <p className="mt-4 text-muted">
            XQuesty reads a candidate's parsed CV and a job's requirements as
            structured skills, then scores how well they overlap. Experience,
            seniority, and must-have skills are weighted, producing a clear
            match percentage instead of a pile of keywords.
          </p>
          <ul className="mt-6 space-y-3 text-ink">
            <li className="flex items-center gap-3"><span className="h-2 w-2 rounded-full bg-brand" /> Skill extraction from CVs and job posts</li>
            <li className="flex items-center gap-3"><span className="h-2 w-2 rounded-full bg-brand" /> Weighted scoring of overlap and experience</li>
            <li className="flex items-center gap-3"><span className="h-2 w-2 rounded-full bg-brand" /> Ranked shortlists for every opening</li>
          </ul>
        </div>

        {/* Visual: CV + Job -> Score */}
        <div className="rounded-2xl border border-gray-100 bg-surface p-8">
          <div className="flex items-center justify-center gap-4">
            <div className="flex w-28 flex-col items-center rounded-xl bg-white p-4 shadow-sm">
              <span className="grid h-10 w-10 place-items-center rounded-lg bg-brand/10 text-brand"><Icon name="cv" className="h-6 w-6" /></span>
              <span className="mt-2 text-sm font-medium text-ink">CV</span>
            </div>
            <IconArrowRight className="h-6 w-6 text-muted" />
            <div className="grid h-24 w-24 place-items-center rounded-full border-4 border-accent text-center">
              <div>
                <div className="text-2xl font-extrabold text-accent">94%</div>
                <div className="text-[10px] uppercase text-muted">match</div>
              </div>
            </div>
            <IconArrowRight className="h-6 w-6 rotate-180 text-muted" />
            <div className="flex w-28 flex-col items-center rounded-xl bg-white p-4 shadow-sm">
              <span className="grid h-10 w-10 place-items-center rounded-lg bg-brand/10 text-brand"><Icon name="briefcase" className="h-6 w-6" /></span>
              <span className="mt-2 text-sm font-medium text-ink">Job</span>
            </div>
          </div>
          <p className="mt-6 text-center text-sm text-muted">
            Skills, experience, and requirements compared in milliseconds.
          </p>
        </div>
      </div>
    </section>
  );
}
