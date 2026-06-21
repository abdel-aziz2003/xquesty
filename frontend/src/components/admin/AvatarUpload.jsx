/*
 * src/components/admin/AvatarUpload.jsx
 * =====================================
 * MVC ROLE: VIEW + inline CONTROLLER. Avatar uploader: file picker AND drag &
 * drop, with a live preview before saving. Falls back to the current avatar /
 * initials when nothing is chosen. No image URL is ever required.
 */

import { useRef, useState } from "react";

import { Avatar } from "../dashboard/DashboardWidgets";

const MAX_BYTES = 2 * 1024 * 1024;

export default function AvatarUpload({ currentSrc, name = "", onUpload }) {
  const inputRef = useRef(null);
  const [preview, setPreview] = useState(null);
  const [dragOver, setDragOver] = useState(false);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");

  const handleFile = async (file) => {
    setError("");
    if (!file) return;
    if (!file.type.startsWith("image/")) {
      setError("Please choose an image file.");
      return;
    }
    if (file.size > MAX_BYTES) {
      setError("Image too large (max 2MB).");
      return;
    }
    setPreview(URL.createObjectURL(file)); // preview before saving
    if (onUpload) {
      setBusy(true);
      try {
        await onUpload(file);
      } catch {
        setError("Upload failed. Try again.");
      } finally {
        setBusy(false);
      }
    }
  };

  const onDrop = (e) => {
    e.preventDefault();
    setDragOver(false);
    handleFile(e.dataTransfer.files?.[0]);
  };

  return (
    <div className="flex flex-col items-center gap-5 sm:flex-row sm:items-center sm:gap-6">
      <Avatar name={name} src={preview || currentSrc} size="h-24 w-24" />
      <div className="flex-1">
        <div
          onDragOver={(e) => { e.preventDefault(); setDragOver(true); }}
          onDragLeave={() => setDragOver(false)}
          onDrop={onDrop}
          onClick={() => inputRef.current?.click()}
          className={`cursor-pointer rounded-2xl border-2 border-dashed p-6 text-center transition ${
            dragOver ? "border-brand bg-brand/5" : "border-gray-300 hover:border-brand/50"
          }`}
        >
          <p className="text-sm font-semibold text-ink">
            Drag &amp; drop an image here, or <span className="text-brand">click to upload</span>
          </p>
          <p className="mt-1 text-xs text-muted">PNG / JPG / WebP up to 2MB</p>
          {preview && (
            <span className="mt-2 inline-block rounded-full bg-brand/10 px-2 py-0.5 text-[11px] font-bold text-brand">
              Preview {busy ? "· saving…" : "· ready"}
            </span>
          )}
          <input
            ref={inputRef}
            type="file"
            accept="image/*"
            className="hidden"
            onChange={(e) => handleFile(e.target.files?.[0])}
          />
        </div>
        {error && <p className="mt-2 text-sm text-red-600">{error}</p>}
      </div>
    </div>
  );
}
