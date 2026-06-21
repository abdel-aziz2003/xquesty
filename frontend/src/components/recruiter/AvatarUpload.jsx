/*
 * src/components/recruiter/AvatarUpload.jsx
 * =========================================
 * MVC ROLE: VIEW + inline CONTROLLER (frontend). The profile-image uploader used
 * on the recruiter settings "My Profile" tab. It supports BOTH a click-to-select
 * file picker AND drag-and-drop, shows a live preview before saving, validates the
 * file type and size on the client (the server re-validates), and falls back to a
 * gender-based static recruiter avatar when nothing has been uploaded.
 *
 * It does not call the API itself — it hands the validated File up to the parent
 * via `onFile(file)` so the parent owns the actual upload + save flow.
 */

import { useEffect, useRef, useState } from "react";

const ACCEPT = ["image/png", "image/jpeg", "image/webp"];
const ACCEPT_EXT = [".png", ".jpg", ".jpeg", ".webp"];
const MAX_BYTES = 2 * 1024 * 1024; // 2MB — matches the backend limit.

export default function AvatarUpload({ currentUrl, fallbackUrl, onFile, busy = false }) {
  const inputRef = useRef(null);
  const [dragOver, setDragOver] = useState(false);
  const [preview, setPreview] = useState(null); // object URL of the picked file
  const [error, setError] = useState("");

  // Revoke the object URL when it changes / unmounts to avoid leaks.
  useEffect(() => {
    return () => {
      if (preview) URL.revokeObjectURL(preview);
    };
  }, [preview]);

  const shown = preview || currentUrl || fallbackUrl || "/avatars/recruiter-generic.svg";

  const validate = (file) => {
    const name = (file.name || "").toLowerCase();
    const okType = ACCEPT.includes(file.type) || ACCEPT_EXT.some((e) => name.endsWith(e));
    if (!okType) return "Unsupported file type. Use PNG, JPG, JPEG or WEBP.";
    if (file.size > MAX_BYTES) return "Image is too large (max 2MB).";
    if (file.size === 0) return "That file is empty.";
    return "";
  };

  const handleFile = (file) => {
    if (!file) return;
    const err = validate(file);
    if (err) {
      setError(err);
      return;
    }
    setError("");
    if (preview) URL.revokeObjectURL(preview);
    setPreview(URL.createObjectURL(file));
    onFile?.(file);
  };

  const onDrop = (e) => {
    e.preventDefault();
    setDragOver(false);
    handleFile(e.dataTransfer.files?.[0]);
  };

  return (
    <div className="flex flex-col items-center gap-4 sm:flex-row sm:items-start">
      {/* Live preview / current / fallback */}
      <img
        src={shown}
        alt="Profile preview"
        className="h-24 w-24 flex-shrink-0 rounded-full object-cover ring-2 ring-brand/20"
      />

      <div className="w-full">
        <div
          role="button"
          tabIndex={0}
          onClick={() => inputRef.current?.click()}
          onKeyDown={(e) => (e.key === "Enter" || e.key === " ") && inputRef.current?.click()}
          onDragOver={(e) => {
            e.preventDefault();
            setDragOver(true);
          }}
          onDragLeave={() => setDragOver(false)}
          onDrop={onDrop}
          className={`flex cursor-pointer flex-col items-center justify-center rounded-2xl border-2 border-dashed px-6 py-6 text-center transition ${
            dragOver ? "border-brand bg-brand/5" : "border-gray-300 hover:border-brand/50 hover:bg-surface"
          } ${busy ? "pointer-events-none opacity-60" : ""}`}
        >
          <p className="text-sm font-semibold text-ink">
            {busy ? "Uploading…" : "Drag & drop or click to upload"}
          </p>
          <p className="mt-1 text-xs text-muted">PNG, JPG, JPEG or WEBP — max 2MB</p>
        </div>

        <input
          ref={inputRef}
          type="file"
          accept={ACCEPT.join(",")}
          className="hidden"
          onChange={(e) => handleFile(e.target.files?.[0])}
        />

        {error && <p className="mt-2 text-xs font-semibold text-red-600">{error}</p>}
      </div>
    </div>
  );
}
