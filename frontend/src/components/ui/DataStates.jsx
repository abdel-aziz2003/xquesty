/*
 * src/components/ui/DataStates.jsx
 * ================================
 * MVC ROLE: VIEW (frontend, presentational). Reusable async-state primitives so
 * every list/table page renders the SAME four states consistently (Sprint 18 UX
 * goal: never an infinite "Loading…", always a clear empty/error state):
 *
 *   <ListSkeleton>  — animated placeholder rows while data loads
 *   <EmptyState>    — friendly "nothing here yet" panel
 *   <ErrorState>    — failure panel with a Retry button (timeout-aware copy)
 *   <Pagination>    — Prev/Next pager driven by total + page size
 *
 * They hold no data; callers pass props. Styling uses the XQuesty Tailwind
 * tokens (bg-brand, text-ink, text-muted) to match the dashboards.
 */

/** N shimmering placeholder rows that mimic a list/table while it loads. */
export function ListSkeleton({ rows = 6 }) {
  return (
    <div className="divide-y divide-gray-100 overflow-hidden rounded-2xl border border-gray-100 bg-white shadow-sm">
      {Array.from({ length: rows }).map((_, i) => (
        <div key={i} className="flex items-center gap-3 p-4" aria-hidden="true">
          <div className="h-10 w-10 animate-pulse rounded-full bg-gray-200" />
          <div className="min-w-0 flex-1 space-y-2">
            <div className="h-3 w-1/3 animate-pulse rounded bg-gray-200" />
            <div className="h-2.5 w-1/2 animate-pulse rounded bg-gray-100" />
          </div>
          <div className="h-6 w-16 animate-pulse rounded-full bg-gray-100" />
        </div>
      ))}
    </div>
  );
}

/** "Nothing to show" panel. */
export function EmptyState({ title = "Nothing here yet", message = "", icon = "📭" }) {
  return (
    <div className="rounded-2xl border border-dashed border-gray-200 bg-white p-12 text-center">
      <div className="mb-2 text-3xl">{icon}</div>
      <p className="font-bold text-ink">{title}</p>
      {message && <p className="mt-1 text-sm text-muted">{message}</p>}
    </div>
  );
}

/** Failure panel with an optional Retry. Shows timeout-specific copy. */
export function ErrorState({ onRetry, timedOut = false, message }) {
  const text =
    message ||
    (timedOut
      ? "This took too long to load. The server may be busy — please try again."
      : "Something went wrong while loading this data.");
  return (
    <div className="rounded-2xl border border-red-200 bg-red-50 p-6 text-center">
      <p className="text-sm font-semibold text-red-600">{text}</p>
      {onRetry && (
        <button
          onClick={onRetry}
          className="mt-3 rounded-lg bg-red-600 px-4 py-1.5 text-sm font-semibold text-white hover:bg-red-700"
        >
          Retry
        </button>
      )}
    </div>
  );
}

/**
 * Prev/Next pager. Renders nothing when everything fits on one page.
 * @param total      total matching rows (from the X-Total-Count header)
 * @param offset     current zero-based offset
 * @param pageSize   rows per page
 * @param onChange   (newOffset) => void
 */
export function Pagination({ total, offset, pageSize, onChange }) {
  if (!total || total <= pageSize) return null;
  const page = Math.floor(offset / pageSize) + 1;
  const pages = Math.ceil(total / pageSize);
  const start = total === 0 ? 0 : offset + 1;
  const end = Math.min(offset + pageSize, total);
  return (
    <div className="mt-4 flex items-center justify-between gap-3 text-sm">
      <p className="text-muted">
        Showing <span className="font-semibold text-ink">{start}–{end}</span> of{" "}
        <span className="font-semibold text-ink">{total}</span>
      </p>
      <div className="flex items-center gap-2">
        <button
          disabled={offset === 0}
          onClick={() => onChange(Math.max(0, offset - pageSize))}
          className="rounded-lg border border-gray-200 px-3 py-1.5 font-semibold text-ink disabled:cursor-not-allowed disabled:opacity-40 hover:enabled:border-brand hover:enabled:text-brand"
        >
          Prev
        </button>
        <span className="text-muted">Page {page} / {pages}</span>
        <button
          disabled={end >= total}
          onClick={() => onChange(offset + pageSize)}
          className="rounded-lg border border-gray-200 px-3 py-1.5 font-semibold text-ink disabled:cursor-not-allowed disabled:opacity-40 hover:enabled:border-brand hover:enabled:text-brand"
        >
          Next
        </button>
      </div>
    </div>
  );
}
