/*
 * PricingSection.jsx
 * ==================
 * Three pricing tiers, data-driven from PRICING. The plan with
 * `highlighted: true` gets a brand border + "Most popular" badge and a filled
 * button; the others get an outline button. id="pricing".
 */

import { useNavigate } from "react-router-dom";
import { PRICING } from "../../data/landingContent";
import { IconCheck } from "./Icons";

export default function PricingSection() {
  // Real client-side navigation (Sprint 2): every plan CTA opens /register.
  const navigate = useNavigate();
  const go = (target) => navigate(target);

  return (
    <section id="pricing" className="bg-surface py-24">
      <div className="mx-auto max-w-7xl px-6 lg:px-12">
        <div className="mx-auto mb-16 max-w-2xl text-center">
          <span className="text-sm font-semibold uppercase tracking-wide text-brand">Pricing</span>
          <h2 className="mt-2 text-4xl font-extrabold text-ink">Transparent pricing</h2>
          <p className="mt-4 text-lg text-muted">Choose the plan that fits your growth.</p>
        </div>

        <div className="grid items-start gap-8 md:grid-cols-3">
          {PRICING.map((plan) => (
            <div
              key={plan.name}
              className={
                "relative flex flex-col rounded-2xl bg-white p-10 " +
                (plan.highlighted
                  ? "z-10 border-4 border-brand shadow-2xl md:scale-105"
                  : "border border-gray-200 transition-all hover:border-brand/30")
              }
            >
              {plan.highlighted && (
                <span className="absolute right-10 top-0 -translate-y-1/2 rounded-full bg-brand px-4 py-1 text-xs font-bold uppercase tracking-widest text-white">
                  Most popular
                </span>
              )}
              <h3 className="text-xl font-bold text-ink">{plan.name}</h3>
              <p className="mt-1 text-sm text-muted">{plan.tagline}</p>
              <div className="mt-6 flex items-end gap-1">
                <span className={"text-4xl font-black " + (plan.highlighted ? "text-brand" : "text-ink")}>{plan.price}</span>
                <span className="mb-1 text-muted">{plan.period}</span>
              </div>

              <ul className="mb-10 mt-6 flex-grow space-y-4">
                {plan.features.map((feature) => (
                  <li key={feature} className="flex items-start gap-3 text-sm text-ink">
                    <IconCheck className="mt-0.5 h-4 w-4 shrink-0 text-accent" />
                    {feature}
                  </li>
                ))}
              </ul>

              <button
                onClick={() => go("/register")}
                className={
                  "w-full rounded-full px-5 py-3 font-bold transition " +
                  (plan.highlighted
                    ? "bg-brand text-white shadow-lg shadow-brand/30 hover:bg-brand-dark"
                    : "border-2 border-brand text-brand hover:bg-brand/5")
                }
              >
                {plan.cta}
              </button>
            </div>
          ))}
        </div>
      </div>
    </section>
  );
}
