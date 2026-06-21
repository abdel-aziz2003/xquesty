"""
docs/tools/capture_code_screenshots.py
======================================
Render source-code files to PNG "screenshots" for the per-sprint MVC chapters.

The MVC_MAPPING.md / sprint PDFs reference code screenshots (Model, View, and
Controller files). Rather than hand-capture each editor window, we render the
actual source files to clean, line-numbered PNGs with Pillow. This keeps the
screenshots in sync with the code and reproducible on any machine.

Usage (from the project root, with the backend venv):
    backend\\.venv\\Scripts\\python.exe docs\\tools\\capture_code_screenshots.py

Live screenshots that need a running browser or the Supabase dashboard
(e.g. the rendered UI pages, the users table) are produced by the other capture
scripts or left as [SCREENSHOT PENDING] placeholders in the PDF.

Dependencies: Pillow (already in docs/tools/requirements.txt).
"""

from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

# --- Paths --------------------------------------------------------------
TOOLS_DIR = Path(__file__).resolve().parent
DOCS_DIR = TOOLS_DIR.parent
ROOT = DOCS_DIR.parent
SPRINTS = DOCS_DIR / "sprints"

FONT_PATH = r"C:\Windows\Fonts\consola.ttf"
FONT_BOLD_PATH = r"C:\Windows\Fonts\consolab.ttf"
FONT_SIZE = 15
LINE_HEIGHT = 21
PAD = 18
GUTTER = 56                       # width reserved for line numbers
MAX_WIDTH_CHARS = 96              # wrap guard for very long lines

# Colors (a calm light theme that matches the PDF palette).
BG = (248, 247, 252)             # surface
CODE_BG = (255, 255, 255)
TEXT = (31, 41, 55)              # ink
LINENO = (156, 163, 175)         # muted
HEADER_BG = (109, 40, 217)       # brand
HEADER_TEXT = (255, 255, 255)
BORDER = (229, 228, 231)


def _font(path: str, size: int) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(path, size)


def render_code(src: Path, out: Path, title: str, line_range=None) -> None:
    """Render a (slice of a) source file to a PNG with a title bar + line numbers."""
    text = src.read_text(encoding="utf-8")
    lines = text.splitlines()
    start = 1
    if line_range:
        a, b = line_range
        lines = lines[a - 1 : b]
        start = a

    # Truncate over-long lines so the image stays a sane width.
    lines = [(ln[:MAX_WIDTH_CHARS] + " ...") if len(ln) > MAX_WIDTH_CHARS else ln
             for ln in lines]

    font = _font(FONT_PATH, FONT_SIZE)
    font_bold = _font(FONT_BOLD_PATH, FONT_SIZE)

    char_w = font.getbbox("M")[2]
    width = PAD * 2 + GUTTER + char_w * (MAX_WIDTH_CHARS + 4)
    header_h = LINE_HEIGHT + PAD
    height = header_h + PAD + LINE_HEIGHT * max(len(lines), 1) + PAD

    img = Image.new("RGB", (width, height), BG)
    draw = ImageDraw.Draw(img)

    # Title bar.
    draw.rectangle([0, 0, width, header_h], fill=HEADER_BG)
    draw.text((PAD, PAD // 2), title, font=font_bold, fill=HEADER_TEXT)

    # Code panel.
    panel_top = header_h + PAD // 2
    draw.rectangle([PAD, panel_top, width - PAD, height - PAD // 2],
                   fill=CODE_BG, outline=BORDER, width=1)

    y = panel_top + PAD // 2
    x_lineno = PAD + 10
    x_code = PAD + GUTTER
    for i, line in enumerate(lines):
        n = str(start + i)
        draw.text((x_lineno, y), n.rjust(3), font=font, fill=LINENO)
        draw.text((x_code, y), line, font=font, fill=TEXT)
        y += LINE_HEIGHT

    out.parent.mkdir(parents=True, exist_ok=True)
    img.save(out)
    print(f"  wrote {out.relative_to(ROOT)}")


def render_text(text: str, out: Path, title: str) -> None:
    """Render an arbitrary block of text (e.g. an MVC flow diagram) to a PNG."""
    lines = text.strip("\n").splitlines() or [""]
    lines = [(ln[:MAX_WIDTH_CHARS] + " ...") if len(ln) > MAX_WIDTH_CHARS else ln
             for ln in lines]
    font = _font(FONT_PATH, FONT_SIZE)
    font_bold = _font(FONT_BOLD_PATH, FONT_SIZE)
    char_w = font.getbbox("M")[2]
    width = PAD * 2 + char_w * (MAX_WIDTH_CHARS + 4)
    header_h = LINE_HEIGHT + PAD
    height = header_h + PAD + LINE_HEIGHT * len(lines) + PAD
    img = Image.new("RGB", (width, height), BG)
    draw = ImageDraw.Draw(img)
    draw.rectangle([0, 0, width, header_h], fill=HEADER_BG)
    draw.text((PAD, PAD // 2), title, font=font_bold, fill=HEADER_TEXT)
    panel_top = header_h + PAD // 2
    draw.rectangle([PAD, panel_top, width - PAD, height - PAD // 2],
                   fill=CODE_BG, outline=BORDER, width=1)
    y = panel_top + PAD // 2
    for line in lines:
        draw.text((PAD + 12, y), line, font=font, fill=TEXT)
        y += LINE_HEIGHT
    out.parent.mkdir(parents=True, exist_ok=True)
    img.save(out)
    print(f"  wrote {out.relative_to(ROOT)}")


# (source path, output screenshot path, title, optional (start,end) line range)
def _shot(sprint_slug, name):
    return SPRINTS / sprint_slug / "screenshots" / name


# The Sprint 3 migration filename (created at STEP 2).
_S3_MIGRATION = next(
    (p for p in (ROOT / "backend/alembic/versions").glob("*candidate_profiles*.py")),
    ROOT / "backend/alembic/versions/_missing_candidate_migration.py",
)

# The Sprint 4 migration filename.
_S4_MIGRATION = next(
    (p for p in (ROOT / "backend/alembic/versions").glob("*recruiter_profiles*.py")),
    ROOT / "backend/alembic/versions/_missing_recruiter_migration.py",
)

# The Sprint 5 migration filename.
_S5_MIGRATION = next(
    (p for p in (ROOT / "backend/alembic/versions").glob("*company_profiles*.py")),
    ROOT / "backend/alembic/versions/_missing_company_migration.py",
)

# The Sprint 6 migration filename.
_S6_MIGRATION = next(
    (p for p in (ROOT / "backend/alembic/versions").glob("*job_offers*.py")),
    ROOT / "backend/alembic/versions/_missing_job_migration.py",
)

# The Sprint 7 migration filename.
_S7_MIGRATION = next(
    (p for p in (ROOT / "backend/alembic/versions").glob("*applications*.py")),
    ROOT / "backend/alembic/versions/_missing_applications_migration.py",
)

# The Sprint 8 migration filename.
_S8_MIGRATION = next(
    (p for p in (ROOT / "backend/alembic/versions").glob("*cvs*.py")),
    ROOT / "backend/alembic/versions/_missing_cvs_migration.py",
)

# The Sprint 9 migration filename.
_S9_MIGRATION = next(
    (p for p in (ROOT / "backend/alembic/versions").glob("*matching_scores*.py")),
    ROOT / "backend/alembic/versions/_missing_matching_migration.py",
)

# The Sprint 10 migration filename.
_S10_MIGRATION = next(
    (p for p in (ROOT / "backend/alembic/versions").glob("*job_offer_links*.py")),
    ROOT / "backend/alembic/versions/_missing_links_migration.py",
)

# The Sprint 13 migration filename.
_S13_MIGRATION = next(
    (p for p in (ROOT / "backend/alembic/versions").glob("*interviews*.py")),
    ROOT / "backend/alembic/versions/_missing_interviews_migration.py",
)

# The Sprint 14 migration filename.
_S14_MIGRATION = next(
    (p for p in (ROOT / "backend/alembic/versions").glob("*notifications*.py")),
    ROOT / "backend/alembic/versions/_missing_notifications_migration.py",
)

# MVC flow diagram rendered to an image for the Sprint 3 MVC chapter.
_S3_FLOW = """
VIEW            Dashboard.jsx  (candidate clicks "My Profile")
  | onClick handler (Controller) -> navigate("/candidate/profile")
  v
CONTROLLER (fe) App.jsx route + RequireAuth -> renders CandidateProfile page
  v
MODEL (fe)      candidateApi.getMyProfile()  --> GET /candidate/profile
  |                                              (404 -> create mode)
  v
VIEW            CandidateProfileForm  (fill fields, submit)
  | onSubmit handler (Controller) -> onSave(data)
  v
MODEL (fe)      candidateApi.createProfile(data) --> POST /candidate/profile
  v
CONTROLLER (be) routers/candidate.py  (require_role "candidate")
  | delegates ->
  v
CONTROLLER (be) candidate_service.create_profile()  (409 if exists)
  v
MODEL (be)      CandidateProfile ORM --> INSERT candidate_profiles (Supabase)
  |
  v  returns CandidateProfileOut
VIEW            CandidateProfile page -> EDIT mode, shows saved profile
"""

# MVC flow diagram for the Sprint 4 Recruiter Module.
_S4_FLOW = """
VIEW            Dashboard.jsx  (recruiter clicks "My Recruiter Profile")
  | onClick handler (Controller) -> navigate("/recruiter/profile")
  v
CONTROLLER (fe) App.jsx route + RequireAuth -> renders RecruiterProfile page
  v
MODEL (fe)      recruiterApi.getMyProfile()  --> GET /recruiter/profile
  |                                              (404 -> create mode)
  v
VIEW            RecruiterProfileForm  (fill fields, submit)
  | onSubmit handler (Controller) -> onSave(data)
  v
MODEL (fe)      recruiterApi.createProfile(data) --> POST /recruiter/profile
  v
CONTROLLER (be) routers/recruiter.py  (require_role "recruiter")
  | delegates ->
  v
CONTROLLER (be) recruiter_service.create_profile()  (409 if exists)
  v
MODEL (be)      RecruiterProfile ORM --> INSERT recruiter_profiles (Supabase)
  |
  v  returns RecruiterProfileOut
VIEW            RecruiterProfile page -> EDIT mode, shows saved profile
"""

# MVC flow diagram for the Sprint 5 Company Module.
_S5_FLOW = """
VIEW            RecruiterDashboard  (recruiter clicks "Company")
  | onClick handler (Controller) -> navigate("/company/profile")
  v
CONTROLLER (fe) App.jsx route + RequireAuth -> renders CompanyProfile page
  v
MODEL (fe)      companyApi.getMyCompany()  --> GET /company/profile
  |                                            (404 -> create mode)
  v
VIEW            CompanyProfileForm  (fill fields, submit)
  | onSubmit handler (Controller) -> onSave(data)
  v
MODEL (fe)      companyApi.createCompany(data) --> POST /company/profile
  v
CONTROLLER (be) routers/company.py  (require_role "recruiter")
  | delegates ->
  v
CONTROLLER (be) company_service.create_company()  (409 if exists)
  v
MODEL (be)      CompanyProfile ORM --> INSERT company_profiles (Supabase)
  |
  v  returns CompanyProfileOut
VIEW            CompanyProfile page -> VIEW mode, shows the saved company header
"""


# MVC flow diagram for the Sprint 6 Job Offers Module.
_S6_FLOW = """
VIEW            JobOffers.jsx  (recruiter clicks "+ New Job")
  | onClick handler (Controller) -> navigate("/jobs/new")
  v
CONTROLLER (fe) App.jsx route + RequireAuth -> renders JobOfferForm page
  v
VIEW            JobOfferForm  (fill title/skills/salary, submit)
  | onSubmit handler (Controller) -> jobApi.createJob(payload)
  v
MODEL (fe)      jobApi.createJob(data) --> POST /jobs
  v
CONTROLLER (be) routers/job.py  (require_role "recruiter")
  | delegates ->
  v
CONTROLLER (be) job_service.create_job()  (400 if no company; attaches company_id)
  v
MODEL (be)      JobOffer ORM --> INSERT job_offers (Supabase)
  |
  v  returns JobOfferOut
VIEW            JobOfferDetails page -> shows the saved job
"""

# API endpoints summary for the Sprint 6 Job Offers Module.
_S6_API = """
Job Offers API  (prefix /jobs)
------------------------------------------------------------------------
GET    /jobs           recruiter   list the current recruiter's jobs
POST   /jobs           recruiter   create a job under the recruiter's company
GET    /jobs/{id}      any authed  fetch one job (candidates can read)
PUT    /jobs/{id}      recruiter   update own job (404 missing / 403 not owner)
DELETE /jobs/{id}      recruiter   delete own job (204)
------------------------------------------------------------------------
Validation: title required; employment_type in {Full-time,Part-time,
Contract,Internship}; experience_level in {Junior,Mid,Senior,Lead};
status in {draft,open,closed}; salary_min/max >= 0; required_skills = list.
"""


# MVC flow diagram for the Sprint 7 Applications Module.
_S7_FLOW = """
VIEW            ApplyJob.jsx  (candidate submits cover letter)
  | onSubmit handler (Controller) -> applicationApi.applyToJob(payload)
  v
MODEL (fe)      applicationApi.applyToJob() --> POST /applications
  v
CONTROLLER (be) routers/application.py  (require_role "candidate")
  | delegates ->
  v
CONTROLLER (be) application_service.apply()  (404 no job; 409 if duplicate)
  v
MODEL (be)      Application ORM --> INSERT applications (Supabase)
  |
  v  returns ApplicationOut (nested job)
VIEW            CandidateApplications page -> shows the application + status

(Recruiter side)
VIEW  RecruiterApplications  -> applicationApi.listApplicantsForJob(jobId)
  -> GET /applications/job/{id} (recruiter owns job) -> applicants + status select
  -> PUT /applications/{id}/status -> application_service.update_status()
"""

_S7_API = """
Applications API  (prefix /applications)
------------------------------------------------------------------------
POST   /applications              candidate  apply (409 dup, 404 no job)
GET    /applications/me           candidate  own applications (nested job)
DELETE /applications/{id}         candidate  withdraw own
GET    /applications/job/{job_id} recruiter  applicants for an owned job
PUT    /applications/{id}/status  recruiter  change status (owns the job)
------------------------------------------------------------------------
status in {applied, reviewing, shortlisted, rejected, accepted}.
One application per (candidate, job) — UNIQUE constraint.
"""


_S8_FLOW = """
VIEW            CVUpload.jsx  (candidate picks a file)
  | onChange handler (Controller) -> cvApi.uploadCV(file)  [multipart]
  v
MODEL (fe)      cvApi.uploadCV() --> POST /cvs/upload
  v
CONTROLLER (be) routers/cv.py  (require_role "candidate")  reads UploadFile bytes
  | delegates ->
  v
CONTROLLER (be) cv_service.save_upload()  (validate type/size -> save file)
  | calls cv_parser.extract_text / parse_skills / parse_experience (placeholder)
  v
MODEL (be)      CV ORM --> INSERT cvs (Supabase); file saved under uploads/cvs
  |
  v  returns CVOut (file_url + parsed_skills + parsed_experience)
VIEW            CVUpload page -> shows the CV + CVParsedInfoSection
"""

_S8_API = """
CV API  (prefix /cvs)
------------------------------------------------------------------------
POST   /cvs/upload   candidate   multipart upload (.pdf/.docx/.txt, <=5MB)
GET    /cvs/me       candidate   list own CVs (with parsed skills/experience)
DELETE /cvs/{id}     candidate   delete own CV (204)
------------------------------------------------------------------------
Files served read-only at /files/cvs/...  Parsing is a placeholder
(keyword skill scan + 'Role at Company' heuristic); real AI in Sprint 9.
"""


_S9_FLOW = """
VIEW            RecruiterMatching.jsx  (recruiter clicks "Recalculate matches")
  | onClick handler (Controller) -> matchingApi.recalcForJob(jobId)
  v
MODEL (fe)      matchingApi.recalcForJob() --> POST /matching/recalculate/job/{id}
  v
CONTROLLER (be) routers/matching.py  (require_role "recruiter")
  | delegates ->
  v
CONTROLLER (be) matching_service.recalc_for_job()  (owns job; loop applicants)
  | rule-based compute_scores(required_skills, cv_skills, exp_count)
  v
MODEL (be)      MatchingScore ORM --> upsert matching_scores (one per cand+job)
  |
  v  returns [MatchingScoreOut] sorted desc
VIEW            RecruiterMatching list / CandidateRecommendations (GET .../candidate/me)
"""

_S9_API = """
Matching API  (prefix /matching)   rule-based: 0.6*skills + 0.25*exp + 0.15*edu
------------------------------------------------------------------------
POST /matching/recalculate/job/{job_id}  recruiter  recompute applicant scores
GET  /matching/job/{job_id}              recruiter  ranked scores (owned job)
GET  /matching/candidate/me              candidate  my matches (recommendations)
------------------------------------------------------------------------
skills_score = matched/required*100 (from latest CV skills);
experience_score = min(#cv-experience*25, 100); education_score = 60 (placeholder).
"""


_S10_FLOW = """
RECRUITER       JobOfferDetails "Share link" -> publicApi.createPublicLink(jobId)
  v             POST /jobs/{id}/public-link (recruiter owns job) -> slug
CONTROLLER (be) public_service.create_or_get_link()  -> JobOfferLink (slug)

PUBLIC VISITOR  PublicJob page (/public/jobs/{slug}, NO auth)
  | getPublicJob(slug) -> GET /public/jobs/{slug}
  v
CONTROLLER (be) public_service.get_public_job()  (active slug, sanitized view)
  v
VIEW            PublicJob renders job + PublicApplicationForm
  | submit -> publicApply(slug, {name,email,cover_letter}) -> POST /public/jobs/{slug}/apply
  v
MODEL (be)      Application (candidate_id NULL, applicant_name/email, source="public")
  v
RECRUITER       sees it in /applications/job/{id} alongside platform applicants
"""

_S10_API = """
Public Links API
------------------------------------------------------------------------
POST /jobs/{id}/public-link     recruiter   create/get shareable slug
GET  /public/jobs/{slug}        PUBLIC      sanitized job view (no auth)
POST /public/jobs/{slug}/apply  PUBLIC      anonymous application (no auth)
------------------------------------------------------------------------
Public apply records an Application with source="public" + applicant_name/email
(candidate_id NULL). One link per job (unique). Closed jobs -> 404.
"""


_S11_FLOW = """
VIEW            RecruiterDashboard.jsx (on mount)
  | useEffect -> dashboardApi.getRecruiterDashboard()
  v
MODEL (fe)      GET /dashboard/recruiter
  v
CONTROLLER (be) routers/dashboard.py (require_role "recruiter")
  | delegates ->
  v
CONTROLLER (be) dashboard_service.recruiter_stats()
  | aggregates JobOffer + Application (+ CompanyProfile) for this recruiter
  v  returns {active_jobs,total_applicants,new_applications,positions_filled,
              pipeline[], recent_applications[], has_company}
VIEW            stat cards + pipeline columns + recent list render LIVE counts
"""

_S11_API = """
Recruiter Dashboard API
------------------------------------------------------------------------
GET /dashboard/recruiter   recruiter   live stats aggregated from existing tables
------------------------------------------------------------------------
returns: active_jobs, total_jobs, total_applicants, new_applications,
shortlisted, positions_filled, has_company, pipeline[stage,count],
recent_applications[id,applicant,role,status,created_at]. No new table.
"""


_S12_FLOW = """
VIEW            CandidateDashboard.jsx (on mount)
  | useEffect -> dashboardApi.getCandidateDashboard()
  v
MODEL (fe)      GET /dashboard/candidate
  v
CONTROLLER (be) routers/dashboard.py (require_role "candidate")
  | delegates -> dashboard_service.candidate_stats()
  |   aggregates Application + CV + CandidateProfile + MatchingScore for me
  v  returns {total_applications,in_review,interviews,offers,cv_count,
              profile_complete,recommendation_count,top_match_score,recent[]}
VIEW            stat cards + completion + recommendations CTA + recent activity (LIVE)
"""

_S12_API = """
Candidate Dashboard API
------------------------------------------------------------------------
GET /dashboard/candidate   candidate   live stats from existing tables
------------------------------------------------------------------------
returns: total_applications, in_review, interviews (0 until Sprint 13),
offers, cv_count, profile_complete, recommendation_count, top_match_score,
recent_applications[]. No new table.
"""


_S13_FLOW = """
VIEW            RecruiterApplications "Schedule" -> /applications/{id}/schedule-interview
  v             ScheduleInterview form -> interviewApi.scheduleInterview(payload)
MODEL (fe)      POST /interviews
  v
CONTROLLER (be) routers/interview.py (require_role "recruiter")
  | delegates -> interview_service.create_interview()
  |   verifies application.job.recruiter_id == me ; inserts Interview
  v
MODEL (be)      Interview ORM --> INSERT interviews
  v
VIEW (candidate) InterviewList /interviews -> GET /interviews/me (role-aware)
VIEW (recruiter) InterviewList -> Reschedule / Mark complete -> PUT /interviews/{id}
"""

_S13_API = """
Interviews API  (prefix /interviews)
------------------------------------------------------------------------
POST /interviews                        recruiter   schedule for an application
GET  /interviews/me                     any authed  my interviews (role-aware)
GET  /interviews/application/{app_id}   any authed  per-application (owner/candidate)
PUT  /interviews/{id}                   recruiter   reschedule / status / notes
------------------------------------------------------------------------
mode in {remote,onsite,phone}; status in {scheduled,completed,cancelled}.
Candidate dashboard "interviews" now counts scheduled interviews.
"""


_S14_FLOW = """
EVENT (be)      candidate applies / status changes / interview scheduled
  | each service calls notification_service.notify(db, user_id, title, msg, type)
  v
MODEL (be)      Notification ORM --> INSERT notifications (best-effort, never raises)

VIEW            NotificationBell (top bar) -> GET /notifications/unread-count -> badge
  | click -> /notifications
  v
VIEW            NotificationsPage -> GET /notifications (role-aware feed)
  | click row -> PUT /notifications/{id}/read  ;  "Mark all" -> PUT /notifications/read-all
"""

_S14_API = """
Notifications API  (prefix /notifications)
------------------------------------------------------------------------
GET /notifications               any authed   my notifications (newest first)
GET /notifications/unread-count  any authed   {unread:N} for the bell badge
PUT /notifications/{id}/read     any authed   mark one read (owner only)
PUT /notifications/read-all      any authed   mark all read
------------------------------------------------------------------------
Auto-created on: new application (recruiter), status change (candidate),
interview scheduled (candidate), public application (recruiter).
"""


_S15_FLOW = """
VIEW            AdminDashboard / AdminUsers / AdminJobs / AdminCompanies (on mount)
  | adminApi.getAdminStats / listUsers / listAdminJobs / listAdminCompanies
  v
MODEL (fe)      GET /admin/stats | /admin/users | /admin/jobs | /admin/companies
  v
CONTROLLER (be) routers/admin.py  (require_role "admin")
  | delegates -> admin_service (stats / list_users / set_user_status / list_jobs / list_companies)
  v  aggregates across users, companies, jobs, applications, interviews
VIEW            stat cards + users table (enable/disable) + jobs/companies lists
(Admins are seeded via backend/seed_admin.py — self-registration is blocked.)
"""

_S15_API = """
Admin API  (prefix /admin, role=admin)
------------------------------------------------------------------------
GET /admin/stats               platform counts (users by role, companies, jobs, apps, interviews)
GET /admin/users[?role=]       list users
PUT /admin/users/{id}/status   enable/disable (cannot disable self)
GET /admin/jobs                all job offers
GET /admin/companies           all companies
------------------------------------------------------------------------
"""


_S17_FLOW = """
ADMIN CONTROL CENTER (Sprint 17)
  VIEW  AdminShell (sidebar: no Settings) + ProfileDropdown (My Profile/Settings/Logout)
        + AdminSettingsLayout (secondary sidebar)
   |
   v  *Api.js (axios)
  MODEL (fe)   adminUsers / adminProfile / adminJobs / adminCompanies / adminMatching / apiKeys
   v
  CONTROLLER (be)  routers/admin_users | admin_settings | admin_jobs | admin_companies
                   | admin_matching | admin_applications   (require_role "admin")
   |  delegates
   v
  CONTROLLER svc   admin_user(EXCLUDES admins) / admin_admin_user(self-protect) /
                   admin_profile(avatar) / api_key(encrypt+mask) / job+company+matching
   v
  MODEL (be)   users(+disabled_at) · admin_profiles · api_keys + existing tables
Avatars: POST /admin/me/avatar -> uploads/avatars -> /files/avatars ; fallback by (role,gender).
API keys: Fernet-encrypted at rest; only masked 'sk-****abcd' ever returned.
"""

_S17_API = """
Admin Control Center API  (role=admin)
------------------------------------------------------------------------
Users (non-admin only):
  GET/POST /admin/users · GET/PUT/DELETE /admin/users/{id}
  PUT /admin/users/{id}/status · PUT /admin/users/{id}/password
Admin users:
  GET/POST /admin/admin-users · PUT/DELETE /admin/admin-users/{id} · PUT .../status
Profile:  GET/PUT /admin/me/profile · PUT /admin/me/password · POST /admin/me/avatar
Jobs:     GET /admin/jobs · GET/PUT/DELETE /admin/jobs/{id}
          GET /admin/jobs/{id}/applications · /matching
Companies:GET /admin/companies · GET/PUT/DELETE /admin/companies/{id}
          GET /admin/companies/{id}/jobs · /applications · /matching
Matching: GET /admin/matching-records (score/company/job/candidate/recruiter filters)
Applications: GET /admin/applications      API keys: GET/POST/PUT/DELETE /admin/settings/api-keys
------------------------------------------------------------------------
Rules: admins excluded from /admin/users; cannot disable/delete self; keys masked.
"""


JOBS = [
    # --- Sprint 0: Architecture & Project Setup --------------------------
    (ROOT / "backend/app/core/config.py",
     _shot("sprint-00-architecture", "08-mvc-model-config-code.png"),
     "MODEL  -  backend/app/core/config.py", None),
    (ROOT / "backend/app/core/database.py",
     _shot("sprint-00-architecture", "09-mvc-model-database-code.png"),
     "MODEL  -  backend/app/core/database.py", None),
    (ROOT / "backend/app/main.py",
     _shot("sprint-00-architecture", "10-mvc-controller-main-code.png"),
     "CONTROLLER  -  backend/app/main.py", None),
    (ROOT / "frontend/src/services/api.js",
     _shot("sprint-00-architecture", "12-mvc-model-api-client-code.png"),
     "MODEL (frontend)  -  src/services/api.js", None),

    # --- Sprint 1: Landing Page -----------------------------------------
    (ROOT / "frontend/src/data/landingContent.js",
     _shot("sprint-01-landing-page", "10-mvc-model-landingcontent-code.png"),
     "MODEL (frontend)  -  src/data/landingContent.js", (1, 40)),
    (ROOT / "frontend/src/components/landing/Icons.jsx",
     _shot("sprint-01-landing-page", "11-mvc-view-icons-code.png"),
     "VIEW  -  src/components/landing/Icons.jsx", (1, 40)),
    (ROOT / "frontend/src/components/landing/Navbar.jsx",
     _shot("sprint-01-landing-page", "12-mvc-controller-navbar-code.png"),
     "CONTROLLER (handlers)  -  src/components/landing/Navbar.jsx", (1, 56)),

    # --- Sprint 2: Authentication ---------------------------------------
    (ROOT / "backend/app/models/user.py",
     _shot("sprint-02-authentication", "06-mvc-model-user-code.png"),
     "MODEL  -  backend/app/models/user.py", None),
    (ROOT / "backend/app/schemas/user.py",
     _shot("sprint-02-authentication", "07-mvc-model-user-schemas-code.png"),
     "MODEL  -  backend/app/schemas/user.py", None),
    (ROOT / "backend/app/schemas/token.py",
     _shot("sprint-02-authentication", "08-mvc-model-token-schemas-code.png"),
     "MODEL  -  backend/app/schemas/token.py", None),
    (ROOT / "backend/alembic/versions/adedd0d2c7e9_create_users_table.py",
     _shot("sprint-02-authentication", "09-mvc-model-users-migration-code.png"),
     "MODEL  -  alembic migration: create users table", None),
    (ROOT / "backend/app/core/database.py",
     _shot("sprint-02-authentication", "11-mvc-model-database-code.png"),
     "MODEL  -  backend/app/core/database.py", None),
    (ROOT / "frontend/src/context/AuthContext.jsx",
     _shot("sprint-02-authentication", "12-mvc-model-authcontext-code.png"),
     "MODEL (frontend)  -  src/context/AuthContext.jsx", None),
    (ROOT / "frontend/src/services/authApi.js",
     _shot("sprint-02-authentication", "13-mvc-model-authapi-code.png"),
     "MODEL (frontend)  -  src/services/authApi.js", (1, 45)),
    (ROOT / "backend/app/routers/auth.py",
     _shot("sprint-02-authentication", "14-mvc-controller-auth-router-code.png"),
     "CONTROLLER  -  backend/app/routers/auth.py", None),
    (ROOT / "backend/app/services/auth_service.py",
     _shot("sprint-02-authentication", "15-mvc-controller-auth-service-code.png"),
     "CONTROLLER  -  backend/app/services/auth_service.py", None),
    (ROOT / "backend/app/core/security.py",
     _shot("sprint-02-authentication", "16-mvc-controller-security-code.png"),
     "CONTROLLER  -  backend/app/core/security.py", None),
    (ROOT / "backend/app/core/deps.py",
     _shot("sprint-02-authentication", "17-mvc-controller-deps-code.png"),
     "CONTROLLER  -  backend/app/core/deps.py", None),
    (ROOT / "backend/app/main.py",
     _shot("sprint-02-authentication", "18-mvc-controller-main-code.png"),
     "CONTROLLER  -  backend/app/main.py", None),
    (ROOT / "frontend/src/components/RequireAuth.jsx",
     _shot("sprint-02-authentication", "19-mvc-controller-requireauth-code.png"),
     "CONTROLLER (frontend)  -  src/components/RequireAuth.jsx", None),
    (ROOT / "frontend/src/App.jsx",
     _shot("sprint-02-authentication", "20-mvc-controller-app-routes-code.png"),
     "CONTROLLER (frontend)  -  src/App.jsx", None),

    # --- Sprint 3: Candidate Module -------------------------------------
    (ROOT / "backend/app/models/candidate.py",
     _shot("sprint-03-candidate-module", "09-mvc-model-candidate-model-code.png"),
     "MODEL  -  backend/app/models/candidate.py", None),
    (ROOT / "backend/app/schemas/candidate.py",
     _shot("sprint-03-candidate-module", "10-mvc-model-candidate-schemas-code.png"),
     "MODEL  -  backend/app/schemas/candidate.py", (45, 110)),
    (_S3_MIGRATION,
     _shot("sprint-03-candidate-module", "11-mvc-model-candidate-migration-code.png"),
     "MODEL  -  alembic migration: create candidate_profiles", None),
    (_S3_MIGRATION,
     _shot("sprint-03-candidate-module", "02-candidate-migration.png"),
     "MODEL  -  alembic migration: create candidate_profiles", None),
    (ROOT / "frontend/src/services/candidateApi.js",
     _shot("sprint-03-candidate-module", "12-mvc-model-candidateapi-code.png"),
     "MODEL (frontend)  -  src/services/candidateApi.js", None),
    (ROOT / "frontend/src/pages/CandidateProfile.jsx",
     _shot("sprint-03-candidate-module", "13-mvc-view-profile-page-code.png"),
     "VIEW (frontend)  -  src/pages/CandidateProfile.jsx", (1, 60)),
    (ROOT / "frontend/src/components/candidate/CandidateProfileForm.jsx",
     _shot("sprint-03-candidate-module", "14-mvc-view-profile-form-code.png"),
     "VIEW (frontend)  -  src/components/candidate/CandidateProfileForm.jsx", (1, 55)),
    (ROOT / "backend/app/routers/candidate.py",
     _shot("sprint-03-candidate-module", "15-mvc-controller-candidate-router-code.png"),
     "CONTROLLER  -  backend/app/routers/candidate.py", None),
    (ROOT / "backend/app/services/candidate_service.py",
     _shot("sprint-03-candidate-module", "16-mvc-controller-candidate-service-code.png"),
     "CONTROLLER  -  backend/app/services/candidate_service.py", None),
    (ROOT / "backend/app/core/deps.py",
     _shot("sprint-03-candidate-module", "17-mvc-controller-deps-reused-code.png"),
     "CONTROLLER (reused)  -  backend/app/core/deps.py", None),

    # --- Sprint 4: Recruiter Module -------------------------------------
    (ROOT / "backend/app/models/recruiter.py",
     _shot("sprint-04-recruiter-module", "09-mvc-model-recruiter-model-code.png"),
     "MODEL  -  backend/app/models/recruiter.py", None),
    (ROOT / "backend/app/schemas/recruiter.py",
     _shot("sprint-04-recruiter-module", "10-mvc-model-recruiter-schemas-code.png"),
     "MODEL  -  backend/app/schemas/recruiter.py", (37, 95)),
    (_S4_MIGRATION,
     _shot("sprint-04-recruiter-module", "11-mvc-model-recruiter-migration-code.png"),
     "MODEL  -  alembic migration: create recruiter_profiles", None),
    (_S4_MIGRATION,
     _shot("sprint-04-recruiter-module", "02-recruiter-migration.png"),
     "MODEL  -  alembic migration: create recruiter_profiles", None),
    (ROOT / "frontend/src/services/recruiterApi.js",
     _shot("sprint-04-recruiter-module", "12-mvc-model-recruiterapi-code.png"),
     "MODEL (frontend)  -  src/services/recruiterApi.js", None),
    (ROOT / "frontend/src/pages/RecruiterProfile.jsx",
     _shot("sprint-04-recruiter-module", "13-mvc-view-profile-page-code.png"),
     "VIEW (frontend)  -  src/pages/RecruiterProfile.jsx", (1, 60)),
    (ROOT / "frontend/src/components/recruiter/RecruiterProfileForm.jsx",
     _shot("sprint-04-recruiter-module", "14-mvc-view-profile-form-code.png"),
     "VIEW (frontend)  -  src/components/recruiter/RecruiterProfileForm.jsx", (1, 52)),
    (ROOT / "backend/app/routers/recruiter.py",
     _shot("sprint-04-recruiter-module", "15-mvc-controller-recruiter-router-code.png"),
     "CONTROLLER  -  backend/app/routers/recruiter.py", None),
    (ROOT / "backend/app/services/recruiter_service.py",
     _shot("sprint-04-recruiter-module", "16-mvc-controller-recruiter-service-code.png"),
     "CONTROLLER  -  backend/app/services/recruiter_service.py", None),
    (ROOT / "backend/app/core/deps.py",
     _shot("sprint-04-recruiter-module", "17-mvc-controller-deps-reused-code.png"),
     "CONTROLLER (reused)  -  backend/app/core/deps.py", None),

    # --- Sprint 5: Company Module ---------------------------------------
    (ROOT / "backend/app/models/company.py",
     _shot("sprint-05-company-module", "10-mvc-model-company-model-code.png"),
     "MODEL  -  backend/app/models/company.py", None),
    (ROOT / "backend/app/schemas/company.py",
     _shot("sprint-05-company-module", "11-mvc-model-company-schemas-code.png"),
     "MODEL  -  backend/app/schemas/company.py", (45, 95)),
    (_S5_MIGRATION,
     _shot("sprint-05-company-module", "12-mvc-model-company-migration-code.png"),
     "MODEL  -  alembic migration: create company_profiles", None),
    (ROOT / "frontend/src/services/companyApi.js",
     _shot("sprint-05-company-module", "13-mvc-model-companyapi-code.png"),
     "MODEL (frontend)  -  src/services/companyApi.js", None),
    (ROOT / "frontend/src/pages/CompanyProfile.jsx",
     _shot("sprint-05-company-module", "14-mvc-view-company-page-code.png"),
     "VIEW (frontend)  -  src/pages/CompanyProfile.jsx", (1, 60)),
    (ROOT / "frontend/src/components/company/CompanyProfileForm.jsx",
     _shot("sprint-05-company-module", "15-mvc-view-company-form-code.png"),
     "VIEW (frontend)  -  src/components/company/CompanyProfileForm.jsx", (1, 55)),
    (ROOT / "backend/app/routers/company.py",
     _shot("sprint-05-company-module", "16-mvc-controller-company-router-code.png"),
     "CONTROLLER  -  backend/app/routers/company.py", None),
    (ROOT / "backend/app/services/company_service.py",
     _shot("sprint-05-company-module", "17-mvc-controller-company-service-code.png"),
     "CONTROLLER  -  backend/app/services/company_service.py", None),
    (ROOT / "backend/app/core/deps.py",
     _shot("sprint-05-company-module", "18-mvc-controller-deps-reused-code.png"),
     "CONTROLLER (reused)  -  backend/app/core/deps.py", None),

    # --- Sprint 6: Job Offers -------------------------------------------
    (ROOT / "backend/app/models/job.py",
     _shot("sprint-06-job-offers", "13-mvc-model-job-model-code.png"),
     "MODEL  -  backend/app/models/job.py", None),
    (ROOT / "backend/app/schemas/job.py",
     _shot("sprint-06-job-offers", "14-mvc-model-job-schemas-code.png"),
     "MODEL  -  backend/app/schemas/job.py", (1, 60)),
    (_S6_MIGRATION,
     _shot("sprint-06-job-offers", "15-mvc-model-job-migration-code.png"),
     "MODEL  -  alembic migration: create job_offers", None),
    (ROOT / "frontend/src/services/jobApi.js",
     _shot("sprint-06-job-offers", "16-mvc-model-jobapi-code.png"),
     "MODEL (frontend)  -  src/services/jobApi.js", None),
    (ROOT / "frontend/src/pages/JobOffers.jsx",
     _shot("sprint-06-job-offers", "17-mvc-view-joblist-code.png"),
     "VIEW (frontend)  -  src/pages/JobOffers.jsx", (1, 55)),
    (ROOT / "frontend/src/pages/JobOfferForm.jsx",
     _shot("sprint-06-job-offers", "18-mvc-view-jobform-code.png"),
     "VIEW (frontend)  -  src/pages/JobOfferForm.jsx", (1, 55)),
    (ROOT / "backend/app/routers/job.py",
     _shot("sprint-06-job-offers", "19-mvc-controller-job-router-code.png"),
     "CONTROLLER  -  backend/app/routers/job.py", None),
    (ROOT / "backend/app/services/job_service.py",
     _shot("sprint-06-job-offers", "20-mvc-controller-job-service-code.png"),
     "CONTROLLER  -  backend/app/services/job_service.py", None),

    # --- Sprint 7: Applications -----------------------------------------
    (ROOT / "backend/app/models/application.py",
     _shot("sprint-07-applications", "13-mvc-model-application-model-code.png"),
     "MODEL  -  backend/app/models/application.py", None),
    (ROOT / "backend/app/schemas/application.py",
     _shot("sprint-07-applications", "14-mvc-model-application-schemas-code.png"),
     "MODEL  -  backend/app/schemas/application.py", None),
    (_S7_MIGRATION,
     _shot("sprint-07-applications", "15-mvc-model-application-migration-code.png"),
     "MODEL  -  alembic migration: create applications", None),
    (ROOT / "frontend/src/services/applicationApi.js",
     _shot("sprint-07-applications", "16-mvc-model-applicationapi-code.png"),
     "MODEL (frontend)  -  src/services/applicationApi.js", None),
    (ROOT / "frontend/src/pages/CandidateApplications.jsx",
     _shot("sprint-07-applications", "17-mvc-view-candidate-apps-code.png"),
     "VIEW (frontend)  -  src/pages/CandidateApplications.jsx", (1, 55)),
    (ROOT / "frontend/src/pages/RecruiterApplications.jsx",
     _shot("sprint-07-applications", "18-mvc-view-recruiter-apps-code.png"),
     "VIEW (frontend)  -  src/pages/RecruiterApplications.jsx", (1, 55)),
    (ROOT / "backend/app/routers/application.py",
     _shot("sprint-07-applications", "19-mvc-controller-application-router-code.png"),
     "CONTROLLER  -  backend/app/routers/application.py", None),
    (ROOT / "backend/app/services/application_service.py",
     _shot("sprint-07-applications", "20-mvc-controller-application-service-code.png"),
     "CONTROLLER  -  backend/app/services/application_service.py", None),

    # --- Sprint 8: CV Upload & Parsing ----------------------------------
    (ROOT / "backend/app/models/cv.py",
     _shot("sprint-08-cv-upload", "13-mvc-model-cv-model-code.png"),
     "MODEL  -  backend/app/models/cv.py", None),
    (ROOT / "backend/app/schemas/cv.py",
     _shot("sprint-08-cv-upload", "14-mvc-model-cv-schemas-code.png"),
     "MODEL  -  backend/app/schemas/cv.py", None),
    (_S8_MIGRATION,
     _shot("sprint-08-cv-upload", "15-mvc-model-cv-migration-code.png"),
     "MODEL  -  alembic migration: create cvs", None),
    (ROOT / "backend/app/services/cv_parser.py",
     _shot("sprint-08-cv-upload", "16-mvc-controller-cv-parser-code.png"),
     "CONTROLLER  -  backend/app/services/cv_parser.py (placeholder parser)", None),
    (ROOT / "frontend/src/services/cvApi.js",
     _shot("sprint-08-cv-upload", "17-mvc-model-cvapi-code.png"),
     "MODEL (frontend)  -  src/services/cvApi.js", None),
    (ROOT / "frontend/src/pages/CVUpload.jsx",
     _shot("sprint-08-cv-upload", "18-mvc-view-cvupload-code.png"),
     "VIEW (frontend)  -  src/pages/CVUpload.jsx", (1, 55)),
    (ROOT / "backend/app/routers/cv.py",
     _shot("sprint-08-cv-upload", "19-mvc-controller-cv-router-code.png"),
     "CONTROLLER  -  backend/app/routers/cv.py", None),
    (ROOT / "backend/app/services/cv_service.py",
     _shot("sprint-08-cv-upload", "20-mvc-controller-cv-service-code.png"),
     "CONTROLLER  -  backend/app/services/cv_service.py", None),

    # --- Sprint 9: AI Matching Engine -----------------------------------
    (ROOT / "backend/app/models/matching.py",
     _shot("sprint-09-ai-matching", "13-mvc-model-matching-model-code.png"),
     "MODEL  -  backend/app/models/matching.py", None),
    (ROOT / "backend/app/schemas/matching.py",
     _shot("sprint-09-ai-matching", "14-mvc-model-matching-schemas-code.png"),
     "MODEL  -  backend/app/schemas/matching.py", None),
    (_S9_MIGRATION,
     _shot("sprint-09-ai-matching", "15-mvc-model-matching-migration-code.png"),
     "MODEL  -  alembic migration: create matching_scores", None),
    (ROOT / "backend/app/services/matching_service.py",
     _shot("sprint-09-ai-matching", "16-mvc-controller-matching-service-code.png"),
     "CONTROLLER  -  backend/app/services/matching_service.py (scoring)", (1, 60)),
    (ROOT / "frontend/src/services/matchingApi.js",
     _shot("sprint-09-ai-matching", "17-mvc-model-matchingapi-code.png"),
     "MODEL (frontend)  -  src/services/matchingApi.js", None),
    (ROOT / "frontend/src/pages/CandidateRecommendations.jsx",
     _shot("sprint-09-ai-matching", "18-mvc-view-recommendations-code.png"),
     "VIEW (frontend)  -  src/pages/CandidateRecommendations.jsx", (1, 55)),
    (ROOT / "frontend/src/pages/RecruiterMatching.jsx",
     _shot("sprint-09-ai-matching", "19-mvc-view-recruiter-matching-code.png"),
     "VIEW (frontend)  -  src/pages/RecruiterMatching.jsx", (1, 55)),
    (ROOT / "backend/app/routers/matching.py",
     _shot("sprint-09-ai-matching", "20-mvc-controller-matching-router-code.png"),
     "CONTROLLER  -  backend/app/routers/matching.py", None),

    # --- Sprint 10: Public Job Links ------------------------------------
    (ROOT / "backend/app/models/job_link.py",
     _shot("sprint-10-public-links", "13-mvc-model-joblink-model-code.png"),
     "MODEL  -  backend/app/models/job_link.py", None),
    (ROOT / "backend/app/schemas/public.py",
     _shot("sprint-10-public-links", "14-mvc-model-public-schemas-code.png"),
     "MODEL  -  backend/app/schemas/public.py", None),
    (_S10_MIGRATION,
     _shot("sprint-10-public-links", "15-mvc-model-links-migration-code.png"),
     "MODEL  -  alembic migration: job_offer_links + public fields", None),
    (ROOT / "backend/app/services/public_service.py",
     _shot("sprint-10-public-links", "16-mvc-controller-public-service-code.png"),
     "CONTROLLER  -  backend/app/services/public_service.py", (1, 60)),
    (ROOT / "frontend/src/services/publicApi.js",
     _shot("sprint-10-public-links", "17-mvc-model-publicapi-code.png"),
     "MODEL (frontend)  -  src/services/publicApi.js", None),
    (ROOT / "frontend/src/pages/PublicJob.jsx",
     _shot("sprint-10-public-links", "18-mvc-view-publicjob-code.png"),
     "VIEW (frontend)  -  src/pages/PublicJob.jsx", (1, 55)),
    (ROOT / "backend/app/routers/public.py",
     _shot("sprint-10-public-links", "19-mvc-controller-public-router-code.png"),
     "CONTROLLER  -  backend/app/routers/public.py", None),
    (ROOT / "frontend/src/components/public/PublicApplicationForm.jsx",
     _shot("sprint-10-public-links", "20-mvc-view-public-form-code.png"),
     "VIEW (frontend)  -  src/components/public/PublicApplicationForm.jsx", (1, 50)),

    # --- Sprint 11: Recruiter Dashboard (stats) -------------------------
    (ROOT / "backend/app/schemas/dashboard.py",
     _shot("sprint-11-recruiter-dashboard", "13-mvc-model-dashboard-schemas-code.png"),
     "MODEL  -  backend/app/schemas/dashboard.py", None),
    (ROOT / "backend/app/services/dashboard_service.py",
     _shot("sprint-11-recruiter-dashboard", "14-mvc-controller-dashboard-service-code.png"),
     "CONTROLLER  -  backend/app/services/dashboard_service.py", None),
    (ROOT / "backend/app/routers/dashboard.py",
     _shot("sprint-11-recruiter-dashboard", "15-mvc-controller-dashboard-router-code.png"),
     "CONTROLLER  -  backend/app/routers/dashboard.py", None),
    (ROOT / "frontend/src/services/dashboardApi.js",
     _shot("sprint-11-recruiter-dashboard", "16-mvc-model-dashboardapi-code.png"),
     "MODEL (frontend)  -  src/services/dashboardApi.js", None),
    (ROOT / "frontend/src/pages/RecruiterDashboard.jsx",
     _shot("sprint-11-recruiter-dashboard", "17-mvc-view-recruiter-dashboard-code.png"),
     "VIEW (frontend)  -  src/pages/RecruiterDashboard.jsx (live data)", (1, 60)),

    # --- Sprint 12: Candidate Dashboard (stats) -------------------------
    (ROOT / "backend/app/services/dashboard_service.py",
     _shot("sprint-12-candidate-dashboard", "13-mvc-controller-candidate-stats-code.png"),
     "CONTROLLER  -  dashboard_service.candidate_stats()", (60, 115)),
    (ROOT / "backend/app/routers/dashboard.py",
     _shot("sprint-12-candidate-dashboard", "14-mvc-controller-dashboard-router-code.png"),
     "CONTROLLER  -  backend/app/routers/dashboard.py", None),
    (ROOT / "frontend/src/pages/CandidateDashboard.jsx",
     _shot("sprint-12-candidate-dashboard", "15-mvc-view-candidate-dashboard-code.png"),
     "VIEW (frontend)  -  src/pages/CandidateDashboard.jsx (live data)", (1, 60)),

    # --- Sprint 13: Interview Management --------------------------------
    (ROOT / "backend/app/models/interview.py",
     _shot("sprint-13-interviews", "13-mvc-model-interview-model-code.png"),
     "MODEL  -  backend/app/models/interview.py", None),
    (ROOT / "backend/app/schemas/interview.py",
     _shot("sprint-13-interviews", "14-mvc-model-interview-schemas-code.png"),
     "MODEL  -  backend/app/schemas/interview.py", (1, 55)),
    (_S13_MIGRATION,
     _shot("sprint-13-interviews", "15-mvc-model-interview-migration-code.png"),
     "MODEL  -  alembic migration: create interviews", None),
    (ROOT / "backend/app/services/interview_service.py",
     _shot("sprint-13-interviews", "16-mvc-controller-interview-service-code.png"),
     "CONTROLLER  -  backend/app/services/interview_service.py", (1, 60)),
    (ROOT / "backend/app/routers/interview.py",
     _shot("sprint-13-interviews", "17-mvc-controller-interview-router-code.png"),
     "CONTROLLER  -  backend/app/routers/interview.py", None),
    (ROOT / "frontend/src/services/interviewApi.js",
     _shot("sprint-13-interviews", "18-mvc-model-interviewapi-code.png"),
     "MODEL (frontend)  -  src/services/interviewApi.js", None),
    (ROOT / "frontend/src/pages/InterviewList.jsx",
     _shot("sprint-13-interviews", "19-mvc-view-interview-list-code.png"),
     "VIEW (frontend)  -  src/pages/InterviewList.jsx", (1, 55)),
    (ROOT / "frontend/src/pages/ScheduleInterview.jsx",
     _shot("sprint-13-interviews", "20-mvc-view-schedule-interview-code.png"),
     "VIEW (frontend)  -  src/pages/ScheduleInterview.jsx", (1, 55)),

    # --- Sprint 14: Notifications ---------------------------------------
    (ROOT / "backend/app/models/notification.py",
     _shot("sprint-14-notifications", "13-mvc-model-notification-model-code.png"),
     "MODEL  -  backend/app/models/notification.py", None),
    (ROOT / "backend/app/schemas/notification.py",
     _shot("sprint-14-notifications", "14-mvc-model-notification-schemas-code.png"),
     "MODEL  -  backend/app/schemas/notification.py", None),
    (_S14_MIGRATION,
     _shot("sprint-14-notifications", "15-mvc-model-notification-migration-code.png"),
     "MODEL  -  alembic migration: create notifications", None),
    (ROOT / "backend/app/services/notification_service.py",
     _shot("sprint-14-notifications", "16-mvc-controller-notification-service-code.png"),
     "CONTROLLER  -  backend/app/services/notification_service.py", None),
    (ROOT / "backend/app/routers/notification.py",
     _shot("sprint-14-notifications", "17-mvc-controller-notification-router-code.png"),
     "CONTROLLER  -  backend/app/routers/notification.py", None),
    (ROOT / "frontend/src/services/notificationApi.js",
     _shot("sprint-14-notifications", "18-mvc-model-notificationapi-code.png"),
     "MODEL (frontend)  -  src/services/notificationApi.js", None),
    (ROOT / "frontend/src/components/dashboard/NotificationBell.jsx",
     _shot("sprint-14-notifications", "19-mvc-view-notification-bell-code.png"),
     "VIEW (frontend)  -  src/components/dashboard/NotificationBell.jsx", None),
    (ROOT / "frontend/src/pages/NotificationsPage.jsx",
     _shot("sprint-14-notifications", "20-mvc-view-notifications-page-code.png"),
     "VIEW (frontend)  -  src/pages/NotificationsPage.jsx", (1, 55)),

    # --- Sprint 15: Admin Panel -----------------------------------------
    (ROOT / "backend/app/schemas/admin.py",
     _shot("sprint-15-admin", "13-mvc-model-admin-schemas-code.png"),
     "MODEL  -  backend/app/schemas/admin.py", None),
    (ROOT / "backend/app/services/admin_service.py",
     _shot("sprint-15-admin", "14-mvc-controller-admin-service-code.png"),
     "CONTROLLER  -  backend/app/services/admin_service.py", (1, 55)),
    (ROOT / "backend/app/routers/admin.py",
     _shot("sprint-15-admin", "15-mvc-controller-admin-router-code.png"),
     "CONTROLLER  -  backend/app/routers/admin.py", (1, 55)),
    (ROOT / "backend/seed_admin.py",
     _shot("sprint-15-admin", "16-admin-seed-script-code.png"),
     "TOOL  -  backend/seed_admin.py (manual admin seeding)", None),
    (ROOT / "frontend/src/services/adminApi.js",
     _shot("sprint-15-admin", "17-mvc-model-adminapi-code.png"),
     "MODEL (frontend)  -  src/services/adminApi.js", None),
    (ROOT / "frontend/src/pages/AdminDashboard.jsx",
     _shot("sprint-15-admin", "18-mvc-view-admin-dashboard-code.png"),
     "VIEW (frontend)  -  src/pages/AdminDashboard.jsx", (1, 55)),
    (ROOT / "frontend/src/pages/admin/AdminUsersPage.jsx",
     _shot("sprint-15-admin", "19-mvc-view-admin-users-code.png"),
     "VIEW (frontend)  -  src/pages/admin/AdminUsersPage.jsx", (1, 55)),
    (ROOT / "frontend/src/components/dashboard/adminChrome.js",
     _shot("sprint-15-admin", "20-mvc-controller-admin-chrome-code.png"),
     "CONTROLLER (frontend, nav)  -  src/components/dashboard/adminChrome.js", None),

    # --- Sprint 17: Advanced Admin Control Center ----------------------
    (ROOT / "backend/app/models/admin_profile.py",
     _shot("sprint-17-advanced-admin-control-center", "20-mvc-model-admin-profile-code.png"),
     "MODEL  -  backend/app/models/admin_profile.py", None),
    (ROOT / "backend/app/models/api_key.py",
     _shot("sprint-17-advanced-admin-control-center", "21-mvc-model-api-key-code.png"),
     "MODEL  -  backend/app/models/api_key.py", None),
    (ROOT / "backend/app/core/crypto.py",
     _shot("sprint-17-advanced-admin-control-center", "22-mvc-controller-crypto-code.png"),
     "CONTROLLER  -  backend/app/core/crypto.py (Fernet encrypt/mask)", (1, 55)),
    (ROOT / "backend/app/services/api_key_service.py",
     _shot("sprint-17-advanced-admin-control-center", "23-mvc-controller-api-key-service-code.png"),
     "CONTROLLER  -  backend/app/services/api_key_service.py", (1, 55)),
    (ROOT / "backend/app/services/admin_user_service.py",
     _shot("sprint-17-advanced-admin-control-center", "24-mvc-controller-admin-user-service-code.png"),
     "CONTROLLER  -  backend/app/services/admin_user_service.py (admins excluded)", (1, 55)),
    (ROOT / "backend/app/routers/admin_users.py",
     _shot("sprint-17-advanced-admin-control-center", "25-mvc-controller-admin-users-router-code.png"),
     "CONTROLLER  -  backend/app/routers/admin_users.py", (1, 55)),
    (ROOT / "backend/app/routers/admin_settings.py",
     _shot("sprint-17-advanced-admin-control-center", "26-mvc-controller-admin-settings-router-code.png"),
     "CONTROLLER  -  backend/app/routers/admin_settings.py", (1, 55)),
    (ROOT / "frontend/src/pages/admin/AdminUsersPage.jsx",
     _shot("sprint-17-advanced-admin-control-center", "27-mvc-view-admin-users-page-code.png"),
     "VIEW (frontend)  -  src/pages/admin/AdminUsersPage.jsx", (1, 55)),
    (ROOT / "frontend/src/components/dashboard/ProfileDropdown.jsx",
     _shot("sprint-17-advanced-admin-control-center", "28-mvc-view-profile-dropdown-code.png"),
     "VIEW (frontend)  -  src/components/dashboard/ProfileDropdown.jsx", (1, 55)),
    (ROOT / "frontend/src/components/admin/AvatarUpload.jsx",
     _shot("sprint-17-advanced-admin-control-center", "29-mvc-view-avatar-upload-code.png"),
     "VIEW (frontend)  -  src/components/admin/AvatarUpload.jsx", (1, 55)),
    (ROOT / "frontend/src/utils/avatars.js",
     _shot("sprint-17-advanced-admin-control-center", "30-mvc-model-avatars-util-code.png"),
     "MODEL (frontend)  -  src/utils/avatars.js (fallback avatars)", None),
    (ROOT / "frontend/src/components/dashboard/adminChrome.js",
     _shot("sprint-17-advanced-admin-control-center", "31-mvc-controller-admin-chrome-code.png"),
     "CONTROLLER (frontend, nav)  -  adminChrome.js (no Settings; +Matching/API Keys)", (1, 55)),
]

# Text diagrams rendered to images: (text, output path, title)
TEXT_JOBS = [
    (_S3_FLOW,
     _shot("sprint-03-candidate-module", "08-mvc-flow-candidate.png"),
     "MVC FLOW  -  Candidate Module"),
    (_S4_FLOW,
     _shot("sprint-04-recruiter-module", "08-mvc-flow-recruiter.png"),
     "MVC FLOW  -  Recruiter Module"),
    (_S5_FLOW,
     _shot("sprint-05-company-module", "08-company-mvc-flow.png"),
     "MVC FLOW  -  Company Module"),
    (_S6_FLOW,
     _shot("sprint-06-job-offers", "08-jobs-mvc-flow.png"),
     "MVC FLOW  -  Job Offers Module"),
    (_S6_API,
     _shot("sprint-06-job-offers", "02-jobs-api.png"),
     "API  -  Job Offers endpoints"),
    (_S7_FLOW,
     _shot("sprint-07-applications", "08-applications-mvc-flow.png"),
     "MVC FLOW  -  Applications Module"),
    (_S7_API,
     _shot("sprint-07-applications", "02-applications-api.png"),
     "API  -  Applications endpoints"),
    (_S8_FLOW,
     _shot("sprint-08-cv-upload", "08-cv-mvc-flow.png"),
     "MVC FLOW  -  CV Upload & Parsing"),
    (_S8_API,
     _shot("sprint-08-cv-upload", "02-cv-api.png"),
     "API  -  CV endpoints"),
    (_S9_FLOW,
     _shot("sprint-09-ai-matching", "08-matching-mvc-flow.png"),
     "MVC FLOW  -  AI Matching Engine"),
    (_S9_API,
     _shot("sprint-09-ai-matching", "02-matching-api.png"),
     "API  -  Matching endpoints"),
    (_S10_FLOW,
     _shot("sprint-10-public-links", "08-public-mvc-flow.png"),
     "MVC FLOW  -  Public Job Links"),
    (_S10_API,
     _shot("sprint-10-public-links", "02-public-api.png"),
     "API  -  Public Links endpoints"),
    (_S11_FLOW,
     _shot("sprint-11-recruiter-dashboard", "08-recruiter-dashboard-flow.png"),
     "FLOW  -  Recruiter Dashboard stats"),
    (_S11_API,
     _shot("sprint-11-recruiter-dashboard", "02-recruiter-dashboard-api.png"),
     "API  -  Recruiter Dashboard endpoint"),
    (_S12_FLOW,
     _shot("sprint-12-candidate-dashboard", "08-candidate-dashboard-flow.png"),
     "FLOW  -  Candidate Dashboard stats"),
    (_S12_API,
     _shot("sprint-12-candidate-dashboard", "02-candidate-dashboard-api.png"),
     "API  -  Candidate Dashboard endpoint"),
    (_S13_FLOW,
     _shot("sprint-13-interviews", "08-interviews-mvc-flow.png"),
     "MVC FLOW  -  Interview Management"),
    (_S13_API,
     _shot("sprint-13-interviews", "02-interviews-api.png"),
     "API  -  Interviews endpoints"),
    (_S14_FLOW,
     _shot("sprint-14-notifications", "08-notifications-mvc-flow.png"),
     "MVC FLOW  -  Notifications"),
    (_S14_API,
     _shot("sprint-14-notifications", "02-notifications-api.png"),
     "API  -  Notifications endpoints"),
    (_S15_FLOW,
     _shot("sprint-15-admin", "08-admin-flow.png"),
     "FLOW  -  Admin Panel"),
    (_S15_API,
     _shot("sprint-15-admin", "02-admin-api.png"),
     "API  -  Admin endpoints"),
    (_S17_FLOW,
     _shot("sprint-17-advanced-admin-control-center", "16-control-center-flow.png"),
     "FLOW  -  Advanced Admin Control Center"),
    (_S17_API,
     _shot("sprint-17-advanced-admin-control-center", "17-control-center-api.png"),
     "API  -  Admin Control Center endpoints"),
]


def main() -> None:
    print("Rendering MVC code screenshots ...")
    made = 0
    for src, out, title, rng in JOBS:
        if not src.exists():
            print(f"  (skip, source missing) {src}")
            continue
        render_code(src, out, title, rng)
        made += 1
    for text, out, title in TEXT_JOBS:
        render_text(text, out, title)
        made += 1
    print(f"Done. Rendered {made} code screenshot(s).")
    print("Note: live UI / Supabase-table screenshots are produced by the "
          "capture_screenshots*.py scripts or left as [SCREENSHOT PENDING].")


if __name__ == "__main__":
    main()
