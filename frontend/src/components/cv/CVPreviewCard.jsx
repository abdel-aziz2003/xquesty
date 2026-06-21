/*
 * src/components/cv/CVPreviewCard.jsx
 * ===================================
 * MVC ROLE: VIEW (frontend, presentational). One uploaded-CV row: file icon,
 * filename, uploaded date, a Download link and a delete action.
 */

import { Icon } from "../dashboard/DashboardIcons";
import { fileUrl } from "../../services/cvApi";

export default function CVPreviewCard({ cv, onDelete }) {
  const date = cv.created_at ? new Date(cv.created_at).toLocaleDateString() : "";
  return (
    <div className="flex items-center gap-3 rounded-xl border border-gray-100 bg-white p-4">
      <span className="grid h-10 w-10 flex-shrink-0 place-items-center rounded-lg bg-brand/10 text-brand">
        <Icon name="cv" className="h-5 w-5" />
      </span>
      <div className="min-w-0 flex-1">
        <p className="truncate font-semibold text-ink">{cv.original_filename}</p>
        <p className="text-xs text-muted">Uploaded {date}</p>
      </div>
      <a
        href={fileUrl(cv.file_url)}
        target="_blank"
        rel="noopener noreferrer"
        className="text-sm font-semibold text-brand hover:underline"
      >
        Download
      </a>
      <button
        onClick={() => onDelete(cv.id)}
        className="grid h-9 w-9 place-items-center rounded-lg text-muted transition hover:bg-surface hover:text-red-600"
        title="Delete"
        aria-label="Delete CV"
      >
        ✕
      </button>
    </div>
  );
}
