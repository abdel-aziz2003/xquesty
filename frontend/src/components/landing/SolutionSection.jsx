/*
 * SolutionSection.jsx
 * ===================
 * The flip side of ProblemSection: how XQuesty fixes it. Two-column layout —
 * copy + a checklist on the left, a simple stat card on the right.
 */

import { IconCheck } from "./Icons";

const POINTS = [
  "Structured profiles instead of messy CVs",
  "AI ranking that reads skills, not just keywords",
  "One place to apply, screen, and interview",
  "Real-time status for everyone involved",
];

export default function SolutionSection() {
  return (
    <section className="bg-surface py-20">
      <div className="mx-auto grid max-w-6xl items-center gap-12 px-6 md:grid-cols-2">
        <div>
          <span className="text-sm font-semibold uppercase tracking-wide text-brand">The solution</span>
          <h2 className="mt-3 text-3xl font-bold text-ink md:text-4xl">
            One intelligent platform for the whole journey
          </h2>
          <p className="mt-4 text-muted">
            XQuesty turns CVs and job posts into structured data, then uses AI to
            match them — replacing guesswork with measurable fit.
          </p>
          <ul className="mt-6 space-y-3">
            {POINTS.map((point) => (
              <li key={point} className="flex items-start gap-3">
                <span className="mt-0.5 grid h-6 w-6 shrink-0 place-items-center rounded-full bg-accent/10 text-accent">
                  <IconCheck className="h-4 w-4" />
                </span>
                <span className="text-ink">{point}</span>
              </li>
            ))}
          </ul>
        </div>

        <div className="grid gap-4 sm:grid-cols-2">
          {[
            { stat: "3x", label: "faster shortlisting" },
            { stat: "92%", label: "average match accuracy" },
            { stat: "1-click", label: "applications" },
            { stat: "24/7", label: "real-time updates" },
          ].map((card) => (
            <div key={card.label} className="rounded-2xl border border-gray-100 bg-white p-6 text-center shadow-sm">
              <div className="text-3xl font-extrabold text-brand">{card.stat}</div>
              <div className="mt-1 text-sm text-muted">{card.label}</div>
            </div>
          ))}
        </div>
      </div>
    </section>
  );
}
