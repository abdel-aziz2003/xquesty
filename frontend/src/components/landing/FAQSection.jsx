/*
 * FAQSection.jsx
 * ==============
 * An accordion of common questions, data-driven from FAQS. Clicking a question
 * expands its answer. `openIndex` state holds which row is open (-1 = none);
 * clicking the open row again closes it. id="faq".
 */

import { useState } from "react";
import { FAQS } from "../../data/landingContent";
import { IconChevronDown } from "./Icons";

export default function FAQSection() {
  const [openIndex, setOpenIndex] = useState(0);

  const toggle = (index) => setOpenIndex(openIndex === index ? -1 : index);

  return (
    <section id="faq" className="py-24">
      <div className="mx-auto max-w-3xl px-6">
        <div className="mb-16 text-center">
          <h2 className="text-4xl font-extrabold text-ink">Frequently asked questions</h2>
          <p className="mt-4 text-lg text-muted">Everything you need to know before getting started.</p>
        </div>

        <div className="space-y-4">
          {FAQS.map((item, index) => {
            const isOpen = openIndex === index;
            return (
              <div
                key={item.q}
                className={
                  "rounded-2xl border bg-white transition-all " +
                  (isOpen ? "border-brand/30 shadow-md" : "border-gray-200")
                }
              >
                <button
                  onClick={() => toggle(index)}
                  className="flex w-full items-center justify-between gap-4 px-6 py-5 text-left"
                  aria-expanded={isOpen}
                >
                  <span className="text-lg font-bold text-ink">{item.q}</span>
                  <IconChevronDown
                    className={"h-5 w-5 shrink-0 text-brand transition-transform " + (isOpen ? "rotate-180" : "")}
                  />
                </button>
                {isOpen && <p className="px-6 pb-5 leading-relaxed text-muted">{item.a}</p>}
              </div>
            );
          })}
        </div>
      </div>
    </section>
  );
}
