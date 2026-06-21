/*
 * src/components/dashboard/DashboardWidgets.jsx
 * ============================================
 * MVC ROLE: VIEW (frontend, presentational components). Small reusable pieces
 * shared by BOTH role dashboards (candidate + recruiter): stat cards, the
 * circular profile-completion ring, checklist rows, section headers and
 * quick-action tiles. They hold no data of their own — everything comes in via
 * props — which keeps the two dashboard pages declarative.
 *
 * Styling uses the XQuesty Tailwind v4 design tokens (bg-brand, text-ink,
 * text-muted, text-accent, bg-surface) so the look matches the approved Stitch
 * mockups.
 */

import { Icon, IconArrowRight, IconCheckCircle, IconCircle, IconTrendUp } from "./DashboardIcons";

/** White rounded card shell used everywhere on the dashboards. */
export function Card({ className = "", children }) {
  return (
    <div className={`rounded-2xl border border-gray-100 bg-white shadow-sm ${className}`}>
      {children}
    </div>
  );
}

/** A small section title with an optional right-aligned action link/button. */
export function SectionHeader({ title, action }) {
  return (
    <div className="mb-5 flex items-center justify-between">
      <h2 className="text-lg font-bold text-ink">{title}</h2>
      {action}
    </div>
  );
}

/**
 * KPI / status card: icon chip, label, big number, and an optional trend badge.
 * `tone` controls the icon-chip color so cards read as a varied row.
 */
export function StatCard({ icon, label, value, trend, trendUp = true, tone = "brand" }) {
  const tones = {
    brand: "bg-brand/10 text-brand",
    accent: "bg-accent/10 text-accent",
    blue: "bg-blue-50 text-blue-600",
    amber: "bg-amber-50 text-amber-600",
  };
  return (
    <Card className="flex flex-col p-5 transition-colors hover:border-brand/30">
      <div className="mb-4 flex items-center justify-between">
        <div className={`grid h-10 w-10 place-items-center rounded-xl ${tones[tone] || tones.brand}`}>
          <Icon name={icon} className="h-5 w-5" />
        </div>
        {trend && (
          <span
            className={`flex items-center gap-1 text-xs font-bold ${
              trendUp ? "text-accent" : "text-muted"
            }`}
          >
            {trendUp && <IconTrendUp className="h-3.5 w-3.5" />}
            {trend}
          </span>
        )}
      </div>
      <p className="text-sm font-medium text-muted">{label}</p>
      <h3 className="mt-1 text-3xl font-black text-ink">{value}</h3>
    </Card>
  );
}

/**
 * Circular progress ring (SVG). Used by the profile / company completion cards.
 * Renders a faint track plus a violet arc proportional to `percent`.
 */
export function ProgressRing({ percent = 0, size = 128, stroke = 12, sublabel = "complete" }) {
  const radius = (size - stroke) / 2;
  const circumference = 2 * Math.PI * radius;
  const offset = circumference * (1 - Math.min(Math.max(percent, 0), 100) / 100);
  const center = size / 2;
  return (
    <div className="relative flex-shrink-0" style={{ width: size, height: size }}>
      <svg width={size} height={size} className="-rotate-90">
        <circle
          className="text-gray-100"
          cx={center}
          cy={center}
          r={radius}
          fill="transparent"
          stroke="currentColor"
          strokeWidth={stroke}
        />
        <circle
          className="text-brand"
          cx={center}
          cy={center}
          r={radius}
          fill="transparent"
          stroke="currentColor"
          strokeWidth={stroke}
          strokeLinecap="round"
          strokeDasharray={circumference}
          strokeDashoffset={offset}
        />
      </svg>
      <div className="absolute inset-0 flex flex-col items-center justify-center">
        <span className="text-2xl font-black text-ink">{percent}%</span>
        <span className="text-[10px] font-bold uppercase tracking-wide text-muted">{sublabel}</span>
      </div>
    </div>
  );
}

/** One row of a completion checklist (done = filled emerald check). */
export function ChecklistItem({ label, done }) {
  return (
    <li className={`flex items-center gap-2 text-sm ${done ? "text-ink" : "text-muted"}`}>
      {done ? (
        <IconCheckCircle className="h-5 w-5 text-accent" />
      ) : (
        <IconCircle className="h-5 w-5 text-gray-300" />
      )}
      {label}
    </li>
  );
}

/**
 * A completion card: ring on the left, title + checklist + CTA on the right.
 * `items` = [{ label, done }]. Shared by candidate (profile) and recruiter
 * (company) dashboards.
 */
export function CompletionCard({ title, percent, items, ctaLabel, onCta }) {
  return (
    <Card className="flex flex-col items-center gap-6 p-6 sm:flex-row sm:gap-8 sm:p-8">
      <ProgressRing percent={percent} />
      <div className="flex-1">
        <h3 className="mb-4 text-lg font-bold text-ink">{title}</h3>
        <ul className="mb-5 grid grid-cols-1 gap-3 sm:grid-cols-2">
          {items.map((it) => (
            <ChecklistItem key={it.label} label={it.label} done={it.done} />
          ))}
        </ul>
        <button
          onClick={onCta}
          className="inline-flex items-center gap-1 text-sm font-bold text-brand hover:underline"
        >
          {ctaLabel} <IconArrowRight className="h-4 w-4" />
        </button>
      </div>
    </Card>
  );
}

/**
 * Quick-action tile. `variant="primary"` renders the filled violet tile used to
 * emphasise the main action (e.g. recruiter "Create Job"); the default is a
 * white tile with a violet icon chip.
 */
export function QuickActionTile({ icon, label, hint, onClick, variant = "default" }) {
  if (variant === "primary") {
    return (
      <button
        onClick={onClick}
        className="flex items-center gap-4 rounded-2xl bg-brand p-5 text-left text-white shadow-md shadow-brand/20 transition-transform hover:-translate-y-0.5"
      >
        <span className="grid h-12 w-12 place-items-center rounded-xl bg-white/20">
          <Icon name={icon} className="h-6 w-6" />
        </span>
        <span>
          <span className="block font-bold">{label}</span>
          {hint && <span className="block text-xs text-white/70">{hint}</span>}
        </span>
      </button>
    );
  }
  return (
    <button
      onClick={onClick}
      className="group flex items-center gap-4 rounded-2xl border border-gray-100 bg-white p-5 text-left shadow-sm transition-all hover:-translate-y-0.5 hover:border-brand/30 hover:shadow-md"
    >
      <span className="grid h-12 w-12 place-items-center rounded-xl bg-brand/10 text-brand transition-colors group-hover:bg-brand group-hover:text-white">
        <Icon name={icon} className="h-6 w-6" />
      </span>
      <span>
        <span className="block font-bold text-ink">{label}</span>
        {hint && <span className="block text-xs text-muted">{hint}</span>}
      </span>
    </button>
  );
}

/**
 * Round avatar. Renders an image when `src` is given (uploaded picture or a
 * gender-based fallback SVG, Sprint 12); otherwise draws initials so there is
 * never a broken image. The image and the initials share the same circle size.
 */
export function Avatar({ name = "", src, size = "h-10 w-10" }) {
  const initials = name
    .split(" ")
    .map((p) => p[0])
    .slice(0, 2)
    .join("")
    .toUpperCase();
  if (src) {
    return (
      <img
        src={src}
        alt={name || "avatar"}
        className={`${size} flex-shrink-0 rounded-full object-cover ring-1 ring-gray-100`}
      />
    );
  }
  return (
    <span
      className={`grid ${size} flex-shrink-0 place-items-center rounded-full bg-brand/10 text-sm font-bold text-brand`}
    >
      {initials || "?"}
    </span>
  );
}
