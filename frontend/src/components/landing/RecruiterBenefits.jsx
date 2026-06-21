/*
 * RecruiterBenefits.jsx
 * =====================
 * "For recruiters" value props. Data-driven from RECRUITER_BENEFITS.
 * Uses a brand-tinted background to visually distinguish it from the
 * candidate section above.
 */

import { RECRUITER_BENEFITS } from "../../data/landingContent";
import { Icon } from "./Icons";

export default function RecruiterBenefits() {
  return (
    <section className="bg-brand py-20 text-white">
      <div className="mx-auto max-w-6xl px-6">
        <div className="max-w-2xl">
          <span className="text-sm font-semibold uppercase tracking-wide text-brand-light">For recruiters</span>
          <h2 className="mt-3 text-3xl font-bold md:text-4xl">Hire the best, in less time</h2>
          <p className="mt-4 text-white/80">Let AI do the first pass so your team focuses on people, not paperwork.</p>
        </div>

        <div className="mt-12 grid gap-6 sm:grid-cols-2 lg:grid-cols-4">
          {RECRUITER_BENEFITS.map((benefit) => (
            <div key={benefit.title} className="rounded-2xl bg-white/10 p-6 backdrop-blur">
              <div className="grid h-11 w-11 place-items-center rounded-xl bg-white/15 text-white">
                <Icon name={benefit.icon} className="h-6 w-6" />
              </div>
              <h3 className="mt-4 font-semibold">{benefit.title}</h3>
              <p className="mt-2 text-sm text-white/80">{benefit.text}</p>
            </div>
          ))}
        </div>
      </div>
    </section>
  );
}
