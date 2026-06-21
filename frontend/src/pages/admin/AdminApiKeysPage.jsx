/*
 * src/pages/admin/AdminApiKeysPage.jsx
 * ====================================
 * MVC ROLE: VIEW + inline CONTROLLER. Settings → API Keys: add/update/delete
 * provider keys (e.g. OpenAI). Keys are encrypted server-side and shown masked.
 */

import { useEffect, useState } from "react";

import AdminSettingsLayout from "../../components/admin/AdminSettingsLayout";
import { Card } from "../../components/dashboard/DashboardWidgets";
import { deleteApiKey, listApiKeys, saveApiKey } from "../../services/apiKeysApi";

export default function AdminApiKeysPage() {
  const [keys, setKeys] = useState([]);
  const [provider, setProvider] = useState("openai");
  const [value, setValue] = useState("");
  const [state, setState] = useState("loading");
  const [msg, setMsg] = useState("");
  const [err, setErr] = useState("");

  const load = () => {
    setState("loading");
    listApiKeys().then((d) => { setKeys(d); setState("ready"); }).catch(() => setState("error"));
  };
  // eslint-disable-next-line react-hooks/set-state-in-effect
  useEffect(() => { load(); }, []);

  const save = async () => {
    setMsg(""); setErr("");
    if (value.trim().length < 8) return setErr("Enter a valid key.");
    try {
      await saveApiKey(provider, value.trim());
      setValue("");
      setMsg("Key saved (stored encrypted; shown masked).");
      load();
    } catch (e) {
      setErr(e?.response?.data?.detail || "Could not save key.");
    }
  };

  const remove = async (k) => {
    if (!window.confirm(`Delete the ${k.provider} key?`)) return;
    await deleteApiKey(k.id);
    load();
  };

  return (
    <AdminSettingsLayout active="apikeys" title="API Keys">
      <h1 className="mb-2 text-2xl font-black text-ink">API Keys</h1>
      <p className="mb-4 text-muted">Keys used by the AI matching engine (CV, profile &amp; job analysis).</p>

      <div className="mb-6 rounded-xl border border-brand/20 bg-brand/5 px-4 py-3 text-sm text-brand">
        🔒 Keys are encrypted at rest and never shown in full after saving.
      </div>

      {msg && <div className="mb-4 rounded-lg border border-accent/30 bg-accent/10 px-4 py-2 text-sm text-accent">{msg}</div>}
      {err && <div className="mb-4 rounded-lg border border-red-200 bg-red-50 px-4 py-2 text-sm text-red-600">{err}</div>}

      <Card className="mb-6 overflow-hidden">
        <div className="border-b border-gray-100 p-5"><h2 className="text-lg font-bold text-ink">Saved keys</h2></div>
        {state === "loading" && <p className="p-6 text-sm text-muted">Loading…</p>}
        {state === "ready" && keys.length === 0 && <p className="p-6 text-center text-sm text-muted">No keys saved yet.</p>}
        {keys.map((k) => (
          <div key={k.id} className="flex items-center justify-between gap-3 border-t border-gray-100 p-4 first:border-t-0">
            <div>
              <p className="text-sm font-bold capitalize text-ink">{k.provider}</p>
              <p className="font-mono text-xs text-muted">{k.masked_key}</p>
            </div>
            <div className="flex items-center gap-3">
              <span className={`rounded-full px-2 py-0.5 text-[10px] font-bold ${k.is_active ? "bg-accent/15 text-accent" : "bg-gray-100 text-muted"}`}>{k.is_active ? "Active" : "Inactive"}</span>
              <span className="hidden text-[11px] text-muted sm:inline">{new Date(k.updated_at).toLocaleDateString()}</span>
              <button onClick={() => remove(k)} className="rounded-lg border border-red-200 px-2.5 py-1 text-xs font-semibold text-red-600 hover:bg-red-50">Delete</button>
            </div>
          </div>
        ))}
      </Card>

      <Card className="p-6">
        <h2 className="mb-4 text-lg font-bold text-ink">Add / update key</h2>
        <div className="grid grid-cols-1 gap-3 sm:grid-cols-[160px_1fr]">
          <label className="block">
            <span className="mb-1 block text-xs font-semibold text-muted">Provider</span>
            <select value={provider} onChange={(e) => setProvider(e.target.value)}
              className="w-full rounded-lg border border-gray-200 px-3 py-2 text-sm outline-none focus:border-brand">
              <option value="openai">OpenAI</option>
            </select>
          </label>
          <label className="block">
            <span className="mb-1 block text-xs font-semibold text-muted">API key</span>
            <input type="password" value={value} onChange={(e) => setValue(e.target.value)} placeholder="sk-…"
              className="w-full rounded-lg border border-gray-200 px-3 py-2 font-mono text-sm outline-none focus:border-brand focus:ring-2 focus:ring-brand/30" />
          </label>
        </div>
        <button onClick={save} className="mt-4 rounded-lg bg-brand px-5 py-2 text-sm font-bold text-white hover:bg-brand-dark">Save key</button>
      </Card>
    </AdminSettingsLayout>
  );
}
