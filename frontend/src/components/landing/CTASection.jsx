/*
 * CTASection.jsx
 * ==============
 * The final conversion block — a bold, full-width brand panel with the primary
 * "Get Started" placeholder button. Last thing before the footer.
 */

import { useNavigate } from "react-router-dom";
import { IconArrowRight } from "./Icons";

export default function CTASection() {
  // Real client-side navigation (Sprint 2): Get Started -> /register, Login -> /login.
  const navigate = useNavigate();
  const go = (target) => navigate(target);

  return (
    <section className="py-24">
      <div className="mx-auto max-w-7xl px-6 lg:px-12">
        <div className="relative overflow-hidden rounded-[3rem] bg-gradient-to-r from-brand to-brand-light px-8 py-16 text-center text-white lg:px-20 lg:py-20">
          <div className="absolute -right-24 -top-24 h-64 w-64 rounded-full bg-white/10 blur-3xl" />
          <div className="relative z-10 space-y-8">
            <h2 className="text-4xl font-black tracking-tight lg:text-6xl">Ready to start hiring smarter?</h2>
            <p className="mx-auto max-w-2xl text-xl leading-relaxed text-white/90">
              Join XQuesty today — whether you're hiring or job hunting, the right
              match is a click away.
            </p>
            <div className="flex flex-col justify-center gap-4 pt-2 sm:flex-row">
              <button onClick={() => go("/register")} className="inline-flex items-center justify-center gap-2 rounded-full bg-white px-10 py-5 text-xl font-black text-brand shadow-2xl transition hover:scale-105">
                Get Started Now <IconArrowRight className="h-5 w-5" />
              </button>
              <button onClick={() => go("/login")} className="rounded-full border-2 border-white/40 px-10 py-5 text-xl font-bold text-white transition hover:bg-white/10">
                Log in
              </button>
            </div>
          </div>
        </div>
      </div>
    </section>
  );
}
