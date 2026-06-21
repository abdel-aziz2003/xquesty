/*
 * src/pages/CVUpload.jsx
 * ======================
 * MVC ROLE: VIEW (frontend) + inline CONTROLLER. The candidate "CV / Documents"
 * page: an upload dropzone, the list of uploaded CVs, and the parsed-info panel.
 * Upload/delete are Controller logic delegating to cvApi. Matches the approved
 * Stitch "CV / Documents" design.
 */

import { useEffect, useRef, useState } from "react";
import { useNavigate } from "react-router-dom";

import { useAuth } from "../context/AuthContext";
import DashboardLayout from "../components/dashboard/DashboardLayout";
import CandidateProfileDropdown from "../components/dashboard/CandidateProfileDropdown";
import { Card } from "../components/dashboard/DashboardWidgets";
import { Icon } from "../components/dashboard/DashboardIcons";
import {
  candidateMobileNav,
  candidateNav,
  makeGo,
} from "../components/dashboard/candidateChrome";
import CVPreviewCard from "../components/cv/CVPreviewCard";
import CVParsedInfoSection from "../components/cv/CVParsedInfoSection";
import { deleteCV, listMyCVs, uploadCV } from "../services/cvApi";

export default function CVUpload() {
  const { user, logout } = useAuth();
  const navigate = useNavigate();
  const go = makeGo(navigate);
  const fileRef = useRef(null);

  const [cvs, setCvs] = useState([]);
  const [state, setState] = useState("loading");
  const [error, setError] = useState("");
  const [uploading, setUploading] = useState(false);

  const load = () =>
    listMyCVs()
      .then((d) => (setCvs(d), setState("ready")))
      .catch(() => setState("error"));

  useEffect(() => {
    load();
  }, []);

  const onLogout = async () => {
    await logout();
    navigate("/");
  };

  const onPick = () => fileRef.current?.click();

  const onFile = async (e) => {
    const file = e.target.files?.[0];
    if (!file) return;
    setError("");
    setUploading(true);
    try {
      await uploadCV(file);
      await load();
    } catch (err) {
      const detail = err?.response?.data?.detail;
      setError(typeof detail === "string" ? detail : "Upload failed. Check the file type and size.");
    } finally {
      setUploading(false);
      if (fileRef.current) fileRef.current.value = "";
    }
  };

  const onDelete = async (id) => {
    if (!window.confirm("Delete this CV?")) return;
    await deleteCV(id);
    load();
  };

  const latest = cvs[0] || null;

  return (
    <DashboardLayout
      title="CV / Documents"
      subtitle="Candidate"
      searchPlaceholder="Search…"
      nav={candidateNav("cv")}
      mobileNav={candidateMobileNav("cv")}
      user={{ name: user?.email?.split("@")[0] || "Candidate", roleLabel: "Candidate" }}
      onNavigate={(item) => go(item.key)}
      onLogout={onLogout}
      profileMenu={<CandidateProfileDropdown />}
    >
      <section className="mb-6">
        <h1 className="text-2xl font-black text-ink sm:text-3xl">CV / Documents</h1>
        <p className="mt-1 text-muted">Upload your CV — we'll extract your skills and experience.</p>
      </section>

      {/* Upload dropzone */}
      <Card className="mb-8 border-2 border-dashed border-brand/30 p-10 text-center">
        <input ref={fileRef} type="file" accept=".pdf,.docx,.doc,.txt" onChange={onFile} className="hidden" />
        <span className="mx-auto mb-3 grid h-14 w-14 place-items-center rounded-2xl bg-brand/10 text-brand">
          <Icon name="upload" className="h-7 w-7" />
        </span>
        <p className="font-semibold text-ink">Drag &amp; drop your CV here or click to browse</p>
        <p className="mt-1 text-sm text-muted">PDF, DOCX or TXT · up to 5MB</p>
        {error && <p className="mt-3 text-sm text-red-600">{error}</p>}
        <button
          onClick={onPick}
          disabled={uploading}
          className="mt-5 rounded-full bg-brand px-6 py-2.5 font-bold text-white shadow-md shadow-brand/20 transition hover:bg-brand-dark disabled:opacity-60"
        >
          {uploading ? "Uploading…" : "Upload CV"}
        </button>
      </Card>

      <div className="grid grid-cols-1 gap-6 lg:grid-cols-12 lg:gap-8">
        <div className="lg:col-span-7">
          <h2 className="mb-4 text-lg font-bold text-ink">Your CVs</h2>
          {state === "loading" && <p className="text-muted">Loading…</p>}
          {state === "error" && (
            <div className="rounded-lg border border-red-200 bg-red-50 px-4 py-3 text-sm text-red-600">
              Could not load your CVs.
            </div>
          )}
          {state === "ready" && cvs.length === 0 && (
            <Card className="p-8 text-center text-muted">No CVs uploaded yet.</Card>
          )}
          <div className="space-y-3">
            {cvs.map((cv) => (
              <CVPreviewCard key={cv.id} cv={cv} onDelete={onDelete} />
            ))}
          </div>
        </div>
        <div className="lg:col-span-5">
          <CVParsedInfoSection cv={latest} />
        </div>
      </div>
    </DashboardLayout>
  );
}
