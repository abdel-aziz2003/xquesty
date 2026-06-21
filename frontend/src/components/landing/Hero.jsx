/*
 * Hero.jsx
 * ========
 * The first thing visitors see: headline, sub-headline, primary CTAs, and a
 * CSS/JSX "product mockup" (a fake "Top matches" card) drawn with no images.
 * Carries id="top" so the logo's #top link returns here.
 */

import { useNavigate } from "react-router-dom";
import { IconArrowRight, IconCheck } from "./Icons";

// Small fake dataset just for the hero mockup card.
const SAMPLE_MATCHES = [
  { name: "Sarah K.", role: "Frontend Engineer", score: 96 },
  { name: "Daniel M.", role: "Data Analyst", score: 91 },
  { name: "Amina B.", role: "UX Designer", score: 88 },
];

export default function Hero() {
  // Real client-side navigation (Sprint 2): the primary CTA opens /register.
  const navigate = useNavigate();
  const go = (target) => navigate(target);

  return (
    <section id="top" className="overflow-hidden bg-gradient-to-b from-surface to-white">
      <div className="mx-auto grid max-w-7xl items-center gap-12 px-6 pt-28 pb-20 md:grid-cols-2 lg:px-12 lg:pt-40 lg:pb-28">
        {/* Left: copy + CTAs */}
        <div className="space-y-8">
          <span className="inline-flex items-center rounded-full bg-brand/10 px-4 py-1.5 text-sm font-semibold tracking-wide text-brand">
            🚀 AI-Powered Recruiting 2.0
          </span>
          <h1 className="text-5xl font-black leading-[1.1] tracking-tight text-ink lg:text-7xl">
            Hire smarter. <br />
            <span className="text-brand">Get hired faster.</span>
          </h1>
          <p className="max-w-xl text-xl leading-relaxed text-muted">
            XQuesty bridges the gap between talent and opportunity using
            intelligent matching. No more sorting through hundreds of noise-filled
            résumés — find your perfect fit in seconds.
          </p>

          <div className="flex flex-wrap gap-4 pt-2">
            <button onClick={() => go("/register")} className="inline-flex items-center gap-2 rounded-full bg-brand px-8 py-4 text-lg font-bold text-white shadow-xl shadow-brand/25 transition hover:-translate-y-0.5 hover:bg-brand-dark">
              Get Started Free <IconArrowRight className="h-5 w-5" />
            </button>
            <button onClick={() => go("/login")} className="inline-flex items-center rounded-full border-2 border-brand px-8 py-4 text-lg font-bold text-brand transition hover:bg-brand/5">
              Log in
            </button>
          </div>

          <ul className="flex flex-wrap gap-x-6 gap-y-2 text-sm text-muted">
            <li className="flex items-center gap-2"><IconCheck className="h-4 w-4 text-accent" /> No credit card</li>
            <li className="flex items-center gap-2"><IconCheck className="h-4 w-4 text-accent" /> Free plan</li>
            <li className="flex items-center gap-2"><IconCheck className="h-4 w-4 text-accent" /> Setup in minutes</li>
          </ul>
        </div>

        {/* Right: fake product card (pure CSS, no image) with a strong glow */}
        <div className="group relative">
          <div className="absolute -inset-4 -z-10 rounded-[2rem] bg-brand/20 blur-2xl transition-all duration-500 group-hover:bg-brand/30" />
          <div className="rounded-2xl border border-gray-100 bg-white p-6 shadow-2xl">
            <div className="flex items-center justify-between">
              <div className="font-semibold text-ink">Top matches</div>
              <div className="text-sm text-muted">12 candidates</div>
            </div>
            <div className="mt-4 space-y-3">
              {SAMPLE_MATCHES.map((m) => (
                <div key={m.name} className="flex items-center gap-3 rounded-xl border border-gray-100 p-3">
                  <div className="grid h-10 w-10 place-items-center rounded-full bg-brand/10 font-semibold text-brand">
                    {m.name.charAt(0)}
                  </div>
                  <div className="flex-1">
                    <div className="text-sm font-semibold text-ink">{m.name}</div>
                    <div className="text-xs text-muted">{m.role}</div>
                  </div>
                  <div className="text-right">
                    <div className="text-sm font-bold text-accent">{m.score}%</div>
                    <div className="mt-1 h-1.5 w-16 overflow-hidden rounded-full bg-gray-100">
                      <div className="h-full rounded-full bg-accent" style={{ width: `${m.score}%` }} />
                    </div>
                  </div>
                </div>
              ))}
            </div>
          </div>
        </div>
      </div>
    </section>
  );
}
