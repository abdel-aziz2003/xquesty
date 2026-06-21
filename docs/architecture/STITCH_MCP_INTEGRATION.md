# XQuesty — Google Stitch MCP Integration

This document explains how XQuesty uses **Google Stitch MCP** for UI design, the
two integration issues we hit, the fix applied, how to verify it, and the
fallback plan. It is written so a future contributor (or session) can pick this
up without rediscovering everything.

---

## 1. What Stitch MCP is used for

Per the project's permanent frontend rule (see
[`frontend-stitch-workflow`](../../) memory and `docs/README.md`), **every sprint
with frontend work must design in Stitch first**, get the design approved, then
implement in React + Tailwind. Stitch is the *design source*; it generates page
layouts/wireframes (desktop/tablet/mobile) that we translate into our existing
React component system.

Stitch MCP server (HTTP transport) is registered via:

```
claude mcp add stitch --transport http \
  --header "X-Goog-Api-Key: <KEY>" \
  https://stitch.googleapis.com/mcp
```

Key tools: `create_project`, `create_design_system` / `update_design_system`,
`generate_screen_from_text`, `generate_variants`, `list_screens`, `get_screen`,
`get_project`, `list_projects`, `list_design_systems`.

---

## 2. The two issues we hit (2026-06-20)

### Issue A — Generation timeout (blocking)

**Symptom:** every `generate_screen_from_text` call returned
`The operation timed out`, and **no screen ever persisted** — `list_screens` for
the new project stayed `{}` for 15+ minutes across ~6 attempts (including a single
minimal Login screen).

**What still worked:** fast operations persisted fine — `create_project`,
`create_design_system`, `update_design_system` (design system version
incremented to v2), and all reads (`list_projects`, `list_design_systems`,
`list_screens`, `get_project`).

**Diagnosis:** Stitch screen generation takes **several minutes**. The MCP client's
per-tool timeout was far shorter, so the client **aborted the request**; the
aborted generation did not commit a screen. Light calls finished under the
timeout and persisted; the heavy generation never did.

**Proof generation/persistence works in general:** pre-existing projects return
full screens via `list_screens`, each with a `screenshot.downloadUrl` and
`htmlCode.downloadUrl`, and one was downloaded and viewed successfully. So the
pipeline is sound — only *our new generation calls* were being cut off.

### Issue B — Tool-discovery schema bug (non-blocking)

`claude mcp get stitch` reports:

```
Status: ! Connected · tools fetch failed
Issue: can't resolve reference #/$defs/ScreenInstance from id #
```

**Diagnosis:** one of Stitch's tool schemas contains an **unresolvable JSON-Schema
`$ref`** (`#/$defs/ScreenInstance`). This breaks the *bulk* `tools/list`
discovery used by the health check ("tools fetch failed"). It is a **server-side
schema bug in the Stitch MCP**, not a configuration error on our side.

**Impact:** low. Individual tools are still callable directly (that is why
`create_project`, `generate_screen_from_text`, `list_screens`, etc. all worked).
**Do not block on bulk tool discovery while direct tool calls succeed.**

---

## 3. The fix (applied)

Raise the MCP timeout so long generations can complete. Added to
`.claude/settings.local.json`:

```json
{
  "env": {
    "MCP_TOOL_TIMEOUT": "600000",
    "MCP_TIMEOUT": "600000"
  }
}
```

| Variable | Value | Meaning |
|----------|-------|---------|
| `MCP_TOOL_TIMEOUT` | `600000` ms (10 min) | Max time for a single MCP **tool call** (covers a multi-minute `generate_screen_from_text`). |
| `MCP_TIMEOUT` | `600000` ms (10 min) | MCP server **startup/connection** timeout. |

> **Critical:** `settings.json` `env` is injected into the Claude Code process at
> **startup**. It does **not** hot-reload into a running session. The session in
> which this was written still used the old timeout (the verification test still
> timed out immediately). **A full Claude Code restart is required** for the new
> timeout to take effect.

---

## 4. Verification procedure (run AFTER restarting Claude Code)

1. **Confirm env is active:**
   ```
   echo "$MCP_TOOL_TIMEOUT $MCP_TIMEOUT"     # expect: 600000 600000
   claude mcp get stitch                     # connection up (tools-fetch warning is OK, see Issue B)
   ```
2. **Generate one minimal Login screen** (project `10981221022030183173`):
   prompt = logo + email field + password field + login button. No variants, no
   design-system change.
3. **Wait for completion** (it should now block up to ~minutes and return, instead
   of an immediate timeout).
4. **Confirm persistence:**
   ```
   list_screens(projectId=10981221022030183173)   # expect a screen entry
   get_screen(name=projects/10981221022030183173/screens/<id>)
   ```
   Verify the screen has both `screenshot.downloadUrl` and `htmlCode.downloadUrl`.
5. **Download proof:** fetch the `screenshot.downloadUrl` to a PNG and view it.

If this succeeds → generation works end-to-end; proceed to Batch 1 (Landing,
Login, Register, Dashboard) per the frontend workflow.

---

## 5. Fallback plan (if generation still fails after restart)

Generation is **not** required to make progress — retrieval is proven working.

1. **Reuse existing Stitch designs.** Project
   `projects/3673419891099320813` ("xQuesty AI Recruitment Platform") already
   contains relevant screens:
   Landing, Recruiter Dashboard, Candidate Dashboard, Admin Console, AI Interview,
   Job Application, Job Pools, Pipeline.
2. **Retrieve** each with `list_screens` / `get_screen`; download
   `screenshot.downloadUrl` (PNG) and `htmlCode.downloadUrl` (HTML).
3. **Implement React** from the retrieved designs (translate into the existing
   React + Tailwind v4 system, keeping the violet brand and all functionality).
4. **Document** in each sprint's `STITCH_DESIGN.md` that the design came from an
   existing Stitch project (with screen names/ids), and that *new* generation was
   blocked by the MCP timeout/schema issue at the time.

---

## 6. Current Stitch assets

| Asset | ID |
|-------|----|
| New project | `projects/10981221022030183173` ("XQuesty — Recruiting Platform UI") |
| Design system | `assets/12818573245432219414` ("XQuesty Brand": violet `#6d28d9`, Inter, rounded, emerald `#059669` accent) |
| Fallback project (existing screens) | `projects/3673419891099320813` ("xQuesty AI Recruitment Platform") |

---

## 7. Status

- [x] Timeout fix written to `.claude/settings.local.json`
- [x] Schema bug documented (server-side, non-blocking)
- [x] Retrieval (`list_screens`/`get_screen` + download) proven working
- [x] **Restart Claude Code** — env now active (`MCP_TOOL_TIMEOUT=600000`, `MCP_TIMEOUT=600000`)
- [x] **Post-restart: single Login generation persists (VERIFIED 2026-06-20)** — screen `78593ebb82094cee93cbec079e0f7ebc`, PNG + HTML downloaded and viewed
- [ ] Phase B: retrofit existing sprints (1 → 2 → 3 → 4) with Stitch designs

> **✅ Generation is now validated end-to-end.** The post-validation summary,
> proof artifacts, and standing workflow live in the companion file
> [`STITCH_INTEGRATION.md`](./STITCH_INTEGRATION.md). This file remains as the
> original investigation record.
