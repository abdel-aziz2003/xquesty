/*
 * Footer.jsx
 * ==========
 * Site footer: logo + tagline, three link columns, social icons, and the
 * copyright line. Links are placeholders (href="#") until those pages exist.
 */

const COLUMNS = [
  { title: "Product", links: ["Features", "Pricing", "How it works", "FAQ"] },
  { title: "Company", links: ["About", "Careers", "Blog", "Contact"] },
  { title: "Legal", links: ["Privacy", "Terms", "Security", "Cookies"] },
];

export default function Footer() {
  const year = 2026; // build-time constant (no runtime Date needed for Sprint 1)

  return (
    <footer className="border-t border-gray-100 bg-surface">
      <div className="mx-auto max-w-6xl px-6 py-14">
        <div className="grid gap-10 md:grid-cols-4">
          {/* Brand */}
          <div>
            <div className="flex items-center gap-2 text-xl font-extrabold text-brand">
              <span className="grid h-8 w-8 place-items-center rounded-lg bg-brand text-white">X</span>
              XQuesty
            </div>
            <p className="mt-4 max-w-xs text-sm text-muted">
              Intelligent recruitment that matches the right people with the
              right opportunities.
            </p>
          </div>

          {/* Link columns */}
          {COLUMNS.map((col) => (
            <div key={col.title}>
              <h4 className="text-sm font-semibold text-ink">{col.title}</h4>
              <ul className="mt-4 space-y-2">
                {col.links.map((link) => (
                  <li key={link}>
                    <a href="#" className="text-sm text-muted transition hover:text-brand">{link}</a>
                  </li>
                ))}
              </ul>
            </div>
          ))}
        </div>

        <div className="mt-12 flex flex-col items-center justify-between gap-4 border-t border-gray-200 pt-6 sm:flex-row">
          <p className="text-sm text-muted">© {year} XQuesty. All rights reserved.</p>
          <p className="text-sm text-muted">Built sprint by sprint as a learning project.</p>
        </div>
      </div>
    </footer>
  );
}
