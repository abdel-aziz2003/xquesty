# Stitch MCP Design — Sprint 2: Authentication

This chapter documents the **Google Stitch** design step (permanent frontend
workflow, STEP 2) for the XQuesty authentication screens — Login and Register —
and the honest handling of the password-reset placeholder. It records the prompts,
generated screens, component mapping, design decisions, and how the React
implementation maps back to the Stitch designs.

> **Context.** Stitch generation was validated on 2026-06-20
> ([`../../architecture/STITCH_INTEGRATION.md`](../../architecture/STITCH_INTEGRATION.md)).
> This is the second sprint of the Phase B retrofit.

---

## 1. Design system

Generated against the shared **XQuesty Brand** design system
(`assets/12818573245432219414`): violet `#6d28d9` primary, emerald `#059669`
accent, Inter typography, rounded cards (ROUND_EIGHT), soft shadows, white card
on a light-violet background, violet focus rings on inputs. Project
`projects/10981221022030183173`.

---

## 2. Prompts sent to Stitch

**Login:** a clean, centered Login page — single white card on a light violet
background; inside: XQuesty logo, "Welcome back" heading, "Log in to your
account" subtext, Email field (placeholder `you@example.com`), Password field,
full-width primary violet "Log in" button, footer line "New to XQuesty? Create an
account". Rounded-2xl card, violet focus rings.

**Register:** a clean, centered sign-up page — same card style; XQuesty logo,
"Create your account" heading, "Join XQuesty in a few seconds." subtext, Email
field, Password field (placeholder "At least 8 characters"), an **"I am a"**
select with options "Candidate (looking for jobs)" / "Recruiter (hiring)",
full-width "Create account" button, footer line "Already have an account? Log in".

---

## 3. Generated screens

| Screen | Stitch ID | Device |
|--------|-----------|--------|
| XQuesty Login Page (Centered) | `projects/10981221022030183173/screens/9bff9853b6ee410fa6986790980fb31b` | DESKTOP |
| XQuesty Registration Page | `projects/10981221022030183173/screens/3f08409726f04d73a2c6a587b1c1f655` | DESKTOP |

Screenshot (PNG) + HTML exports are archived under [`stitch/`](stitch/)
(`login.*`, `register.*`).

### Login design
![Stitch login design](screenshots/stitch-login.png)

### Register design
![Stitch register design](screenshots/stitch-register.png)

---

## 4. Component mapping (Stitch → React)

| Stitch design element | React file | MVC |
|-----------------------|------------|-----|
| Login card | `pages/Login.jsx` | View (+ inline Controller `onSubmit`) |
| Register card (with role select) | `pages/Register.jsx` | View (+ inline Controller `onSubmit`) |
| Password reset link target | `pages/ForgotPassword.jsx` (new) | View |
| Token persistence ("Remember me") | `services/authApi.js` `tokenStore` | Model |
| Auth actions (`login(…, remember)`) | `context/AuthContext.jsx` | Model |
| Routes (`/login`, `/register`, `/forgot-password`) | `App.jsx` | Controller |

The auth screens are centered cards and are inherently responsive (a single
`max-w-md` column), so one desktop design each was sufficient; the layout reflows
unchanged on mobile.

---

## 5. Design decisions & extras implemented

The retrofit follows the Stitch **visual** design and, per the approved scope,
also implements the feasible **extras** Stitch suggested — while keeping XQuesty's
real functionality and not faking anything:

1. **Remember me (implemented, functional).** A checkbox on Login. It is a real
   feature: checked → tokens in `localStorage` (persist across browser restarts),
   unchecked → `sessionStorage` (cleared when the tab closes). Verified by the
   "session persists after reload" integration check.
2. **Password show/hide toggle (implemented).** An eye icon inside the password
   field on both Login and Register — purely frontend, matches the Stitch design.
3. **Forgot password? (implemented honestly).** The link routes to a new
   `/forgot-password` page that **clearly states reset is coming soon** and points
   to support. A real reset flow needs a backend (reset-token endpoint +
   transactional email) that does not exist yet, so we did **not** ship a fake
   form. When the backend lands, that page becomes the real form.
4. **Social login (NOT implemented).** Stitch added "Sign in with Google" / SSO /
   GitHub buttons. These require OAuth provider integration on the backend, which
   does not exist — shipping non-functional buttons would mislead users, so they
   were intentionally omitted. (Future sprint if OAuth is added.)
5. **Visual polish (fuller rebuild).** The auth cards were restyled to match the
   Stitch layout closely: **centered logo + centered header**, inputs with
   **leading icons** (mail / lock / user) on a light fill (`rounded-xl`, `py-3`,
   `focus:ring-2`), a bold full-width `py-4` submit button with `shadow-lg` and an
   arrow + `active:scale` press, larger card padding (`p-10 md:p-12`) on the
   `#f5f3ff` background, and a `hover:shadow-2xl` lift. The ForgotPassword page
   shares the same card styling.

---

## 6. How the implementation was verified

`docs/tools/capture_screenshots_sprint02.py` runs a live browser integration test
against both servers and captures the screenshots embedded here. All **12 checks
pass**, including the new `'Forgot password?' navigates to /forgot-password` and
`Session persists after reload` (which exercises the Remember-me default). See the
SPRINT_REPORT verification section for the full list.
