/*
 * src/pages/RecruiterProfile.jsx
 * ==============================
 * MVC ROLE: VIEW (frontend) with a small CONTROLLER effect. The page renders the
 * recruiter profile screen and the form; its useEffect/onSave logic is
 * Controller work — it loads the profile from the recruiterApi Model, decides
 * create vs edit mode, and routes the save to the right Model call.
 *
 * One page, two modes:
 *   GET /recruiter/profile -> 200 => EDIT (prefilled)   |   404 => CREATE (empty)
 */

import { useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";

import { useAuth } from "../context/AuthContext";
import RecruiterProfileForm from "../components/recruiter/RecruiterProfileForm";
import {
  createProfile,
  getMyProfile,
  updateProfile,
} from "../services/recruiterApi";

export default function RecruiterProfile() {
  const { user } = useAuth();
  const navigate = useNavigate();

  const [profile, setProfile] = useState(null);
  // mode: "loading" | "create" | "edit" | "error"
  const [mode, setMode] = useState("loading");
  const [loadError, setLoadError] = useState("");
  const [justSaved, setJustSaved] = useState(false);

  useEffect(() => {
    let active = true;
    getMyProfile()
      .then((p) => {
        if (!active) return;
        setProfile(p);
        setMode("edit");
      })
      .catch((err) => {
        if (!active) return;
        if (err?.response?.status === 404) {
          setMode("create"); // no profile yet -> empty form
        } else if (err?.response?.status === 403) {
          setLoadError("Only recruiter accounts can manage a recruiter profile.");
          setMode("error");
        } else {
          setLoadError("Could not load your profile. Please try again.");
          setMode("error");
        }
      });
    return () => {
      active = false;
    };
  }, []);

  // CONTROLLER: route the save to create (POST) or update (PUT) by current mode.
  const onSave = async (payload) => {
    const saved =
      mode === "create"
        ? await createProfile(payload)
        : await updateProfile(payload);
    setProfile(saved);
    setMode("edit");
    setJustSaved(true); // page-level confirmation (survives the form remount)
    return saved;
  };

  return (
    <div className="min-h-screen bg-surface">
      <header className="border-b border-gray-100 bg-white">
        <div className="mx-auto flex max-w-3xl items-center justify-between px-6 py-4">
          <div className="flex items-center gap-2 text-xl font-extrabold text-brand">
            <span className="grid h-8 w-8 place-items-center rounded-lg bg-brand text-white">X</span>
            XQuesty
          </div>
          <button
            onClick={() => navigate("/dashboard")}
            className="rounded-lg border border-brand px-4 py-2 text-sm font-semibold text-brand transition hover:bg-brand hover:text-white"
          >
            Back to dashboard
          </button>
        </div>
      </header>

      <main className="mx-auto max-w-3xl px-6 py-10">
        <h1 className="text-2xl font-bold text-ink">
          {mode === "create" ? "Create your recruiter profile" : "My recruiter profile"}
        </h1>
        <p className="mt-1 text-muted">
          {mode === "create"
            ? "Tell candidates who you are. You can complete the rest later."
            : "Keep your recruiter information up to date."}
        </p>

        {justSaved && mode === "edit" && (
          <div className="mt-6 rounded-lg border border-emerald-200 bg-emerald-50 px-4 py-2 text-sm text-emerald-700">
            Your profile has been saved.
          </div>
        )}

        <div className="mt-8 rounded-2xl border border-gray-100 bg-white p-6 shadow-sm sm:p-8">
          {mode === "loading" && (
            <p className="text-muted">Loading your profile…</p>
          )}

          {mode === "error" && (
            <div className="rounded-lg border border-red-200 bg-red-50 px-4 py-3 text-sm text-red-600">
              {loadError}
            </div>
          )}

          {(mode === "create" || mode === "edit") && (
            <RecruiterProfileForm
              key={mode}            /* remount when switching create->edit */
              initial={profile}
              onSave={onSave}
              mode={mode}
            />
          )}
        </div>

        {mode === "edit" && profile && (
          <p className="mt-4 text-xs text-muted">
            Signed in as {user?.email} · profile id {profile.id}
          </p>
        )}
      </main>
    </div>
  );
}
