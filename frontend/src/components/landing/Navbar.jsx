/*
 * Navbar.jsx
 * ==========
 * Sticky top navigation. Holds the logo, in-page anchor links, and the two
 * placeholder auth buttons. On small screens the links collapse behind a
 * hamburger button — the only React state in this component (`open`).
 */

import { useState } from "react";
import { useNavigate } from "react-router-dom";
import { NAV_LINKS } from "../../data/landingContent";
import { IconMenu, IconClose } from "./Icons";

export default function Navbar() {
  const [open, setOpen] = useState(false);

  // Real client-side navigation (Sprint 2): React Router moves between pages
  // without a full reload. Login -> /login, Get Started -> /register.
  const navigate = useNavigate();
  const go = (target) => navigate(target);

  return (
    <header className="sticky top-0 z-50 border-b border-gray-100 bg-white/90 backdrop-blur">
      <nav className="mx-auto flex max-w-6xl items-center justify-between px-6 py-4">
        {/* Logo */}
        <a href="#top" className="flex items-center gap-2 text-xl font-extrabold text-brand">
          <span className="grid h-8 w-8 place-items-center rounded-lg bg-brand text-white">X</span>
          XQuesty
        </a>

        {/* Desktop links */}
        <ul className="hidden items-center gap-8 md:flex">
          {NAV_LINKS.map((link) => (
            <li key={link.href}>
              <a href={link.href} className="text-sm font-medium text-muted transition hover:text-ink">
                {link.label}
              </a>
            </li>
          ))}
        </ul>

        {/* Desktop actions — pill buttons (Stitch design) */}
        <div className="hidden items-center gap-3 md:flex">
          <button onClick={() => go("/login")} className="rounded-full border border-brand px-5 py-2 text-sm font-semibold text-brand transition hover:bg-brand/5 active:scale-95">
            Log in
          </button>
          <button onClick={() => go("/register")} className="rounded-full bg-brand px-6 py-2 text-sm font-semibold text-white shadow-lg shadow-brand/20 transition hover:bg-brand-dark active:scale-95">
            Get Started
          </button>
        </div>

        {/* Mobile hamburger */}
        <button className="text-ink md:hidden" aria-label="Toggle menu" onClick={() => setOpen(!open)}>
          {open ? <IconClose /> : <IconMenu />}
        </button>
      </nav>

      {/* Mobile dropdown menu */}
      {open && (
        <div className="border-t border-gray-100 bg-white md:hidden">
          <ul className="px-6 py-4">
            {NAV_LINKS.map((link) => (
              <li key={link.href}>
                <a href={link.href} onClick={() => setOpen(false)} className="block py-2 font-medium text-ink">
                  {link.label}
                </a>
              </li>
            ))}
            <li className="mt-3 flex gap-3">
              <button onClick={() => go("/login")} className="flex-1 rounded-full border border-brand px-4 py-2 font-semibold text-brand">
                Log in
              </button>
              <button onClick={() => go("/register")} className="flex-1 rounded-full bg-brand px-4 py-2 font-semibold text-white">
                Get Started
              </button>
            </li>
          </ul>
        </div>
      )}
    </header>
  );
}
