# XQuesty — Stitch Integration (Validated)

**Status: ✅ Generation proven working end-to-end on 2026-06-20.**

This document is the authoritative record of the XQuesty ↔ **Google Stitch MCP**
integration: the problem we hit, the configuration that fixed it, the proof that
generation now works, and the standing workflow every frontend sprint follows.

> For the original, blow-by-blow investigation notes (including the two issues as
> first diagnosed), see the companion file
> [`STITCH_MCP_INTEGRATION.md`](./STITCH_MCP_INTEGRATION.md). This file is the
> *post-validation* summary and is the one to read first.

---

## 1. What Stitch is and why XQuesty uses it

Per the project's **permanent frontend rule**, every sprint that contains
frontend work must be **designed in Google Stitch first**, reviewed, and only
then implemented in React + Tailwind v4. Stitch is the *design source of truth*:
it generates high-fidelity screens (desktop / tablet / mobile) from a text
prompt, each backed by a downloadable **screenshot (PNG)** and **HTML** export.
We translate those designs into the existing React component system, keeping the
XQuesty violet brand and all functionality.

Stitch MCP is registered over HTTP transport:

```
claude mcp add stitch --transport http \
  --header "X-Goog-Api-Key: <KEY>" \
  https://stitch.googleapis.com/mcp
```

Key tools: `create_project`, `create_design_system` / `update_design_system`,
`generate_screen_from_text`, `generate_variants`, `list_screens`, `get_screen`,
`get_project`, `list_projects`, `list_design_systems`.

---

## 2. The timeout issue (root cause)

**Symptom (before the fix):** every `generate_screen_from_text` call returned
`The operation timed out`, and **no screen ever persisted** — `list_screens`
stayed empty for 15+ minutes across multiple attempts, including a single minimal
Login screen.

**What always worked:** fast operations persisted fine — `create_project`,
`create_design_system`, `update_design_system`, and all reads (`list_projects`,
`list_screens`, `get_screen`, `get_project`). Retrieval was never the problem.

**Root cause:** Stitch screen generation legitimately takes **several minutes**.
The MCP client's per-tool timeout was far shorter, so the client **aborted** the
request mid-flight; an aborted generation never committed a screen. Light calls
finished under the old timeout and persisted; the heavy generation never did.

> There is also a **non-blocking** server-side schema bug: `claude mcp get stitch`
> reports `tools fetch failed` / `can't resolve reference #/$defs/ScreenInstance`.
> This only breaks *bulk* tool discovery in the health check — individual tools
> are still callable directly, which is why everything works. **Do not block on
> the bulk-discovery warning.** (Detail in `STITCH_MCP_INTEGRATION.md` Issue B.)

---

## 3. Configuration (the fix)

Raise the MCP timeouts so multi-minute generations can complete. Set in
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
| `MCP_TOOL_TIMEOUT` | `600000` ms (10 min) | Max time for a single MCP **tool call** — covers a multi-minute `generate_screen_from_text`. |
| `MCP_TIMEOUT` | `600000` ms (10 min) | MCP server **startup / connection** timeout. |

> **Critical operational note:** `settings.json` `env` is injected at Claude Code
> **startup** and does **not** hot-reload into a running session. After changing
> these values you **must fully restart Claude Code** for them to take effect.
> The session in which the fix was first written still used the old timeout and
> still failed; the *next* session (this one) picked up `600000`/`600000` and
> generation succeeded immediately.

---

## 4. Proof of success (2026-06-20)

A single minimal **Login screen** was generated as the validation test, in
project `10981221022030183173` using design system `assets/12818573245432219414`
("XQuesty Brand": violet `#6d28d9`, Inter, rounded, emerald `#059669` accent).

| Check | Result |
|-------|--------|
| `MCP_TOOL_TIMEOUT` / `MCP_TIMEOUT` active in session | ✅ `600000` / `600000` |
| `generate_screen_from_text` completes (no timeout) | ✅ returned `screenMetadata.status = COMPLETE` |
| Screen persists / retrievable | ✅ `get_screen` returns screen `78593ebb82094cee93cbec079e0f7ebc` |
| Screenshot exported | ✅ downloaded `stitch-proof/login-test-screenshot.png` (84.9 KB) |
| HTML exported | ✅ downloaded `stitch-proof/login-test.html` (11.8 KB) |
| Visual verification | ✅ rendered: centered card, XQuesty logo, "Welcome back", email + password fields, violet "Log in" button, Google sign-in, footer |

Proof artifacts are committed under
[`stitch-proof/`](./stitch-proof/) next to this document:

- `login-test-screenshot.png` — the generated screen render
- `login-test.html` — the generated HTML export

> Note on consistency: immediately after generation, `list_screens` can briefly
> return `{}` (eventual consistency). Use the screen `id`/`name` returned by
> `generate_screen_from_text` with `get_screen` to confirm persistence rather
> than relying on `list_screens` instantly reflecting the new screen.

---

## 5. The standing Stitch → React workflow

For every frontend sprint (and the Phase B retrofit of Sprints 1–4):

1. **Architecture** — define pages, layouts, components, routes, responsive
   behavior in the sprint's `SPRINT_*.md`.
2. **Generate** — call `generate_screen_from_text` with the sprint prompt(s),
   always passing the XQuesty `designSystem` for brand consistency. Generate
   per device type (DESKTOP / TABLET / MOBILE) where responsive proof is needed.
   **Do not retry on timeout** — if it times out, poll `get_screen` every ~30 s
   (up to ~10 times); the generation often still completes server-side.
3. **Retrieve & download** — `get_screen` → download `screenshot.downloadUrl`
   (PNG) and `htmlCode.downloadUrl` (HTML) into the sprint's `screenshots/` and
   a `stitch/` folder.
4. **Review** — confirm the design matches the architecture and brand.
5. **Implement** — translate into React + Tailwind v4, keeping the violet brand
   and all existing functionality.
6. **Document** — write/refresh the sprint's `STITCH_DESIGN.md` (prompt,
   generated layouts, component hierarchy, responsive strategy, screenshots,
   design decisions, React mapping), update `MVC_MAPPING.md` and the other
   `SPRINT_*.md` docs.
7. **Regenerate the sprint PDF** — `python docs/tools/build_pdf.py <n>`
   (the builder already includes the `STITCH_DESIGN.md` chapter).
8. **Verify** — build passes, routing works, responsive layout works, docs/PDF
   in sync.

---

## 6. Current Stitch assets

| Asset | ID |
|-------|----|
| Validation / UI project | `projects/10981221022030183173` ("XQuesty — Recruiting Platform UI") |
| Design system | `assets/12818573245432219414` ("XQuesty Brand": violet `#6d28d9`, Inter, rounded, emerald `#059669`) |
| Fallback project (pre-existing screens) | `projects/3673419891099320813` ("xQuesty AI Recruitment Platform") |
| Validation Login screen | `projects/10981221022030183173/screens/78593ebb82094cee93cbec079e0f7ebc` |

---

## 7. Fallback (only if generation regresses)

Generation is no longer required to make progress — retrieval is proven and the
fallback project already holds relevant screens (Landing, Recruiter/Candidate
Dashboards, Admin, AI Interview, Job Application, Job Pools, Pipeline). If a
future Stitch outage breaks generation: retrieve existing screens with
`list_screens`/`get_screen`, download the PNG + HTML, implement from those, and
note in the sprint's `STITCH_DESIGN.md` that the design came from an existing
project. See `STITCH_MCP_INTEGRATION.md` §5 for the full fallback procedure.

---

*This integration is validated. Frontend work may now design in Stitch first as
the permanent workflow requires.*
