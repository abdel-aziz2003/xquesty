/*
 * src/pages/admin/AdminMatchingRecordsPage.jsx
 * ============================================
 * MVC ROLE: VIEW + inline CONTROLLER. Admin inspection of matching records with
 * a score-range filter; shows candidate × job × company + sub-scores + reason.
 */

import { useEffect, useState } from "react";

import AdminShell from "../../components/admin/AdminShell";
import { Card } from "../../components/dashboard/DashboardWidgets";
import { ScoreBar } from "../../components/admin/ScoreBar";
import { scoreColor } from "../../utils/score";
import { listMatchingRecords } from "../../services/adminMatchingApi";

export default function AdminMatchingRecordsPage() {
  const [rows, setRows] = useState([]);
  const [min, setMin] = useState("");
  const [max, setMax] = useState("");
  const [state, setState] = useState("loading");

  const load = () => {
    setState("loading");
    const filters = {};
    if (min !== "") filters.min_score = Number(min);
    if (max !== "") filters.max_score = Number(max);
    listMatchingRecords(filters)
      .then((d) => { setRows(d); setState("ready"); })
      .catch(() => setState("error"));
  };

  useEffect(() => {
    const t = setTimeout(load, 250);
    return () => clearTimeout(t);
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [min, max]);

  return (
    <AdminShell active="matching" title="Matching Records" search="Search…">
      <section className="mb-6">
        <h1 className="text-2xl font-black text-ink sm:text-3xl">Matching Records</h1>
        <p className="mt-1 text-muted">AI candidate–job match results across the platform.</p>
      </section>

      <div className="mb-4 flex flex-wrap items-center gap-3">
        <span className="text-sm font-semibold text-muted">Score range</span>
        <input type="number" min="0" max="100" value={min} onChange={(e) => setMin(e.target.value)} placeholder="min"
          className="w-24 rounded-lg border border-gray-200 px-3 py-1.5 text-sm outline-none focus:border-brand" />
        <span className="text-muted">–</span>
        <input type="number" min="0" max="100" value={max} onChange={(e) => setMax(e.target.value)} placeholder="max"
          className="w-24 rounded-lg border border-gray-200 px-3 py-1.5 text-sm outline-none focus:border-brand" />
      </div>

      {state === "loading" && <p className="text-muted">Loading…</p>}
      {state === "error" && <div className="rounded-lg border border-red-200 bg-red-50 px-4 py-3 text-sm text-red-600">Could not load matching records.</div>}
      {state === "ready" && rows.length === 0 && <Card className="p-10 text-center text-muted">No matching records.</Card>}

      {rows.length > 0 && (
        <Card className="divide-y divide-gray-100 overflow-hidden">
          {rows.map((m) => (
            <div key={m.id} className="p-4">
              <div className="mb-2 flex items-center justify-between gap-3">
                <div className="min-w-0">
                  <p className="truncate text-sm font-bold text-ink">{m.candidate_name || `Candidate #${m.candidate_id}`}</p>
                  <p className="truncate text-[11px] text-muted">{[m.job_title, m.company_name].filter(Boolean).join(" · ")}</p>
                </div>
                <span className={`text-lg font-black ${scoreColor(m.score)}`}>{Math.round(m.score)}%</span>
              </div>
              <div className="grid grid-cols-1 gap-2 sm:grid-cols-3">
                <ScoreBar label="Skills" value={m.skills_score} />
                <ScoreBar label="Experience" value={m.experience_score} />
                <ScoreBar label="Education" value={m.education_score} />
              </div>
              {m.explanation && <p className="mt-2 text-[11px] text-muted">{m.explanation}</p>}
              <p className="mt-1 text-[10px] text-muted">{new Date(m.created_at).toLocaleDateString()}</p>
            </div>
          ))}
        </Card>
      )}
    </AdminShell>
  );
}
