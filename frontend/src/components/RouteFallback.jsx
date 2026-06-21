/*
 * src/components/RouteFallback.jsx
 * ===============================
 * MVC ROLE: VIEW (frontend). The Suspense fallback shown while a lazily-loaded
 * route chunk is being fetched (Sprint 18 code-splitting). Deliberately tiny so
 * it ships in the initial bundle and paints instantly — a centered brand
 * spinner rather than a blank screen.
 */

export default function RouteFallback() {
  return (
    <div className="grid min-h-screen place-items-center bg-surface">
      <div className="flex flex-col items-center gap-3">
        <div className="h-10 w-10 animate-spin rounded-full border-4 border-brand/20 border-t-brand" />
        <p className="text-sm font-semibold text-muted">Loading…</p>
      </div>
    </div>
  );
}
