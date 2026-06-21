/*
 * CandidateBenefits.jsx
 * =====================
 * "For candidates" value props. Data-driven from CANDIDATE_BENEFITS.
 * Visually paired with RecruiterBenefits (mirror layout) to show XQuesty
 * serves both sides.
 */

import { CANDIDATE_BENEFITS } from "../../data/landingContent";
import { Icon } from "./Icons";

export default function CandidateBenefits() {
  return (
    <section className="py-20">
      <div className="mx-auto max-w-6xl px-6">
        <div className="max-w-2xl">
          <span className="text-sm font-semibold uppercase tracking-wide text-brand">For candidates</span>
          <h2 className="mt-3 text-3xl font-bold text-ink md:text-4xl">Land the role that fits you</h2>
          <p className="mt-4 text-muted">Spend less time searching and more time interviewing.</p>
        </div>

        <div className="mt-12 grid gap-6 sm:grid-cols-2 lg:grid-cols-4">
          {CANDIDATE_BENEFITS.map((benefit) => (
            <div key={benefit.title} className="rounded-2xl bg-surface p-6">
              <div className="grid h-11 w-11 place-items-center rounded-xl bg-white text-brand shadow-sm">
                <Icon name={benefit.icon} className="h-6 w-6" />
              </div>
              <h3 className="mt-4 font-semibold text-ink">{benefit.title}</h3>
              <p className="mt-2 text-sm text-muted">{benefit.text}</p>
            </div>
          ))}
        </div>
      </div>
    </section>
  );
}
