/*
 * src/components/recruiter/JobPublicLinkCard.jsx
 * ==============================================
 * MVC ROLE: VIEW + inline CONTROLLER (frontend). The shareable public-link panel
 * on the recruiter's job-details page. It shows the job's public application URL
 * with Copy and Regenerate actions. Every job gets a link automatically on
 * creation (backend), so this resolves the existing slug; Regenerate issues a
 * fresh slug (the old link stops working) via PUT /jobs/{id}/public-link/regenerate.
 */

import { useEffect, useState } from "react";

import { createPublicLink, regeneratePublicLink } from "../../services/publicApi";
import { Card } from "../dashboard/DashboardWidgets";
import { Icon } from "../dashboard/DashboardIcons";

/** Build the absolute share URL from a slug. */
function urlFor(slug) {
  return slug ? `${window.location.origin}/public/jobs/${slug}` : "";
}

export default function JobPublicLinkCard({ jobId, initialSlug }) {
  const [slug, setSlug] = useState(initialSlug || "");
  const [copied, setCopied] = useState(false);
  const [busy, setBusy] = useState("");
  const [error, setError] = useState("");

  // Ensure a link exists (create-or-fetch) if the job didn't carry a slug.
  useEffect(() => {
    if (slug) return;
    createPublicLink(jobId)
      .then((l) => setSlug(l.slug))
      .catch(() => setError("Could not load the public link."));
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [jobId]);

  const url = urlFor(slug);

  const copy = async () => {
    try {
      await navigator.clipboard?.writeText(url);
      setCopied(true);
      setTimeout(() => setCopied(false), 2000);
    } catch {
      setError("Copy failed — select and copy the URL manually.");
    }
  };

  const regenerate = async () => {
    if (!window.confirm("Regenerate the public link? The current link will stop working.")) return;
    setBusy("regen");
    setError("");
    try {
      const l = await regeneratePublicLink(jobId);
      setSlug(l.slug);
      setCopied(false);
    } catch {
      setError("Could not regenerate the link.");
    } finally {
      setBusy("");
    }
  };

  return (
    <Card className="p-6">
      <div className="mb-3 flex items-center gap-2">
        <Icon name="link" className="h-5 w-5 text-brand" />
        <h2 className="text-lg font-bold text-ink">Public application link</h2>
      </div>
      <p className="mb-4 text-sm text-muted">
        Share this link anywhere. Anyone can view the job and apply; candidates are
        prompted to sign in, and recruiters/admins are blocked from applying.
      </p>

      <div className="flex flex-col gap-2 sm:flex-row">
        <input
          readOnly
          value={url}
          onFocus={(e) => e.target.select()}
          className="w-full flex-1 rounded-xl border border-gray-200 bg-surface px-4 py-2.5 text-sm text-ink outline-none"
        />
        <div className="flex gap-2">
          <button
            onClick={copy}
            disabled={!slug}
            className="rounded-xl bg-brand px-4 py-2.5 text-sm font-bold text-white transition hover:bg-brand-dark disabled:opacity-60"
          >
            {copied ? "Copied!" : "Copy"}
          </button>
          <button
            onClick={regenerate}
            disabled={!slug || busy === "regen"}
            className="rounded-xl border border-gray-200 px-4 py-2.5 text-sm font-semibold text-ink transition hover:bg-surface disabled:opacity-60"
          >
            {busy === "regen" ? "…" : "Regenerate"}
          </button>
        </div>
      </div>

      {url && (
        <a
          href={url}
          target="_blank"
          rel="noopener noreferrer"
          className="mt-3 inline-block text-sm font-semibold text-brand hover:underline"
        >
          Open public page ↗
        </a>
      )}
      {error && <p className="mt-2 text-sm font-semibold text-red-600">{error}</p>}
    </Card>
  );
}
