/*
 * FeaturesSection.jsx
 * ===================
 * Data-driven grid of product features. Maps over FEATURES from
 * landingContent.js — add a feature there and a card appears here.
 * id="features" is the anchor target for the navbar "Features" link.
 */

import { FEATURES } from "../../data/landingContent";
import { Icon } from "./Icons";

export default function FeaturesSection() {
  return (
    <section id="features" className="py-24">
      <div className="mx-auto max-w-7xl px-6 lg:px-12">
        <div className="mx-auto mb-16 max-w-2xl text-center">
          <span className="text-sm font-semibold uppercase tracking-wide text-brand">Platform</span>
          <h2 className="mt-2 text-4xl font-extrabold text-ink">
            Powerful tools for modern teams
          </h2>
          <p className="mt-4 text-lg text-muted">
            A complete toolkit for candidates and recruiters, powered by AI.
          </p>
        </div>

        <div className="grid gap-8 md:grid-cols-2 lg:grid-cols-3">
          {FEATURES.map((feature) => (
            <div key={feature.title} className="group rounded-2xl border border-gray-100 bg-white p-8 shadow-sm transition-all hover:shadow-xl">
              <div className="mb-6 grid h-12 w-12 place-items-center rounded-xl bg-accent/10 text-accent transition-transform group-hover:scale-110">
                <Icon name={feature.icon} className="h-6 w-6" />
              </div>
              <h3 className="mb-3 text-xl font-bold text-ink">{feature.title}</h3>
              <p className="leading-relaxed text-muted">{feature.text}</p>
            </div>
          ))}
        </div>
      </div>
    </section>
  );
}
