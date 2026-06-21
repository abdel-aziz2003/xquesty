/*
 * HowItWorksSection.jsx
 * =====================
 * Numbered steps explaining the flow. Data-driven from STEPS. The connecting
 * line is a CSS border that only shows on desktop (md+). id="how-it-works".
 */

import { STEPS } from "../../data/landingContent";

export default function HowItWorksSection() {
  return (
    <section id="how-it-works" className="overflow-hidden bg-surface py-24">
      <div className="mx-auto max-w-7xl px-6 lg:px-12">
        <div className="mx-auto mb-16 max-w-2xl text-center">
          <span className="text-sm font-semibold uppercase tracking-wide text-brand">Process</span>
          <h2 className="mt-2 text-4xl font-extrabold text-ink">The XQuesty Journey</h2>
          <p className="mt-4 text-lg text-muted">From sign-up to hire in four simple steps.</p>
        </div>

        <div className="relative grid gap-8 md:grid-cols-4">
          {/* Connector line behind the badges (desktop only) */}
          <div className="absolute left-0 top-8 z-0 hidden h-0.5 w-full bg-gray-200 md:block" />
          {STEPS.map((step) => (
            <div key={step.number} className="relative z-10 text-center">
              <div className="mx-auto grid h-16 w-16 place-items-center rounded-full bg-brand text-xl font-black text-white shadow-lg shadow-brand/30">
                {step.number}
              </div>
              <h3 className="mt-6 text-lg font-bold text-ink">{step.title}</h3>
              <p className="mt-2 text-sm text-muted">{step.text}</p>
            </div>
          ))}
        </div>
      </div>
    </section>
  );
}
