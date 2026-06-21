# MVC Chapter — Sprint 3: Candidate Module

## Sprint title
**Sprint 03 — Candidate Module** (a candidate creates and manages a professional
profile: `candidate_profiles` table, `/candidate/profile` CRUD API, React profile
page wired into the dashboard).

> **Design-stage mapping.** This sprint is documented *before* the code is
> written. The "Important code" blocks below are the **intended** design; the
> code screenshots are marked *planned* and are rendered at STEP 8. After
> implementation, this file and the screenshots reflect the real files.

## MVC Overview

Sprint 3 reuses the Sprint 2 auth plumbing and adds one feature across all three
MVC layers, on both sides.

| Layer | Question | Sprint 3 files |
|-------|----------|----------------|
| **Model** | *What is the data and how is it stored/shaped?* | `models/candidate.py`, `schemas/candidate.py`, the Alembic migration — plus, on the frontend, `services/candidateApi.js` |
| **View** | *What does the user see?* | `pages/CandidateProfile.jsx`, `components/candidate/CandidateProfileForm.jsx` — plus the **Candidate Dashboard**: `pages/CandidateDashboard.jsx` and the shared `components/dashboard/` shell (`DashboardLayout.jsx`, `DashboardWidgets.jsx`, `DashboardIcons.jsx`) |
| **Controller** | *What receives the request and coordinates logic?* | `routers/candidate.py`, `services/candidate_service.py`, `core/deps.py` (reused), `main.py` — plus, on the frontend, the form `onSubmit` handler, the `/candidate/profile` route in `App.jsx`, and the **role dispatcher** `pages/Dashboard.jsx` (routes a candidate to `CandidateDashboard`) with the dashboard's inline nav/quick-action handlers |

---

## Model Files

### File
`backend/app/models/candidate.py` *(NEW)*

**Why it is Model:**
A SQLAlchemy ORM class that maps Python objects to the `candidate_profiles`
table — the persistent data structure for a candidate's profile. No HTTP, no UI.

**Purpose:**
Define the table: UUID `id`, one-to-one `user_id` FK, and the profile fields.

**Important code (planned):**
```python
import uuid
from sqlalchemy import ForeignKey, String, Text, DateTime, func, Uuid, Integer
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.core.database import Base

class CandidateProfile(Base):
    __tablename__ = "candidate_profiles"
    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=uuid.uuid4)
    user_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("users.id", ondelete="CASCADE"),
        unique=True, nullable=False, index=True,
    )
    first_name: Mapped[str] = mapped_column(String(100), nullable=False)
    last_name:  Mapped[str] = mapped_column(String(100), nullable=False)
    phone:      Mapped[str | None] = mapped_column(String(20))
    country:    Mapped[str | None] = mapped_column(String(100))
    city:       Mapped[str | None] = mapped_column(String(100))
    headline:   Mapped[str | None] = mapped_column(String(200))
    bio:        Mapped[str | None] = mapped_column(Text)
    profile_picture_url: Mapped[str | None] = mapped_column(String(500))
    created_at: Mapped[...] = mapped_column(DateTime(timezone=True), server_default=func.now())
    updated_at: Mapped[...] = mapped_column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())
    user = relationship("User", back_populates="candidate_profile")
```

**Screenshot:**
![Model — CandidateProfile model](screenshots/09-mvc-model-candidate-model-code.png) *(planned, STEP 8)*

**Why UUID id + integer user_id:** the profile's own id is a non-sequential UUID;
`user_id` must be an integer to match `users.id` (Sprint 2). The `unique=True` on
`user_id` is what makes the relationship one-to-one.

---

### File
`backend/app/schemas/candidate.py` *(NEW)*

**Why it is Model:**
Pydantic schemas are data-shape definitions — they validate the structure of data
crossing the API boundary. Model layer, separate from the table.

**Purpose:**
`CandidateProfileCreate` (input, first/last required), `CandidateProfileUpdate`
(all optional, partial PUT), `CandidateProfileOut` (response, incl. id/timestamps).

**Important code (planned):**
```python
import re
from pydantic import BaseModel, ConfigDict, Field, field_validator
PHONE_RE = re.compile(r"^[+]?[0-9 ()-]{7,20}$")

class CandidateProfileCreate(BaseModel):
    first_name: str = Field(min_length=1, max_length=100)
    last_name:  str = Field(min_length=1, max_length=100)
    phone:      str | None = Field(default=None, max_length=20)
    country:    str | None = Field(default=None, max_length=100)
    city:       str | None = Field(default=None, max_length=100)
    headline:   str | None = Field(default=None, max_length=200)
    bio:        str | None = Field(default=None, max_length=2000)
    profile_picture_url: str | None = Field(default=None, max_length=500)

    @field_validator("phone")
    @classmethod
    def check_phone(cls, v):
        if v and not PHONE_RE.match(v):
            raise ValueError("Invalid phone number format")
        return v

class CandidateProfileUpdate(BaseModel):
    # same fields, all Optional -> partial update
    ...

class CandidateProfileOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: uuid.UUID
    user_id: int
    first_name: str
    last_name: str
    # ... + optional fields + created_at/updated_at
```

**Screenshot:**
![Model — candidate schemas](screenshots/10-mvc-model-candidate-schemas-code.png) *(planned, STEP 8)*

**Explanation:**
Three schemas separate *create* (strict), *update* (lenient/partial), and *output*
(safe response) — the same input/output discipline used for `User` in Sprint 2.

---

### File
`backend/alembic/versions/xxxx_create_candidate_profiles.py` *(NEW, generated)*

**Why it is Model:**
A migration physically creates the table the model maps to — part of how the
Model is persisted.

**Purpose:**
`op.create_table("candidate_profiles", ...)` with the unique `user_id`, FK to
`users`, and NOT NULL on `first_name`/`last_name`.

**Important code (planned, auto-generated then reviewed):**
```python
def upgrade():
    op.create_table(
        "candidate_profiles",
        sa.Column("id", sa.Uuid(), primary_key=True),
        sa.Column("user_id", sa.Integer(), sa.ForeignKey("users.id", ondelete="CASCADE"), nullable=False),
        sa.Column("first_name", sa.String(100), nullable=False),
        # ... remaining columns ...
        sa.UniqueConstraint("user_id", name="uq_candidate_profiles_user_id"),
    )
    op.create_index("ix_candidate_profiles_user_id", "candidate_profiles", ["user_id"], unique=True)
```

**Screenshot:**
![Model — migration](screenshots/11-mvc-model-candidate-migration-code.png) *(planned)*
![Model — candidate_profiles table](screenshots/01-candidate-table.png) *(planned — live Supabase)*

**Explanation:**
Model first (the `CandidateProfile` class), then the migration turns that shape
into a real table via `DIRECT_URL`.

---

### File (frontend Model)
`frontend/src/services/candidateApi.js` *(NEW)*

**Why it is Model:**
The API client — how the frontend fetches/sends profile data. It reuses the
Sprint 2 axios instance, so auth/refresh are inherited. Data-access layer, no UI.

**Purpose:**
`getMyProfile()`, `createProfile(data)`, `updateProfile(data)`, `getProfileById(id)`.

**Important code (planned):**
```js
import api from "./authApi"; // axios instance with Bearer + refresh interceptors

export const getMyProfile   = ()    => api.get("/candidate/profile").then(r => r.data);
export const createProfile  = (d)   => api.post("/candidate/profile", d).then(r => r.data);
export const updateProfile  = (d)   => api.put("/candidate/profile", d).then(r => r.data);
export const getProfileById = (id)  => api.get(`/candidate/profile/${id}`).then(r => r.data);
```

**Screenshot:**
![Model — candidateApi client](screenshots/12-mvc-model-candidateapi-code.png) *(planned)*

**Explanation:**
Views never call axios directly — they go through this Model. Reusing the
`authApi` instance means the token handling written in Sprint 2 is not duplicated.

---

## View Files

### File
`frontend/src/pages/CandidateProfile.jsx` *(NEW)*

**Why it is View:**
The screen the candidate sees to manage their profile. It loads the data and
renders the form (its mode-selection effect is a small Controller part).

**Purpose:**
On mount, fetch the profile; choose **create** (404) or **edit** (200) mode;
render `CandidateProfileForm`; call create/update on save.

**Important code (planned):**
```jsx
const [profile, setProfile] = useState(null);
const [mode, setMode] = useState("loading");
useEffect(() => {
  getMyProfile()
    .then((p) => { setProfile(p); setMode("edit"); })
    .catch((e) => { if (e.response?.status === 404) setMode("create"); });
}, []);
const onSave = (data) =>
  (mode === "create" ? createProfile(data) : updateProfile(data))
    .then((p) => { setProfile(p); setMode("edit"); });
return <CandidateProfileForm initial={profile} onSave={onSave} mode={mode} />;
```

**Screenshot:**
![View — profile page empty (create)](screenshots/04-profile-page-empty.png) *(planned)*
![View — profile page filled (edit)](screenshots/05-profile-page-filled.png) *(planned)*

**Explanation:**
One page serves both create and edit — the only difference is which Model call
`onSave` makes. The page presents; the Model does the work.

---

### File
`frontend/src/components/candidate/CandidateProfileForm.jsx` *(NEW)*

**Why it is View:**
The form the user fills in — inputs for every field plus inline error display.
(Its `onSubmit` is the inline Controller handler.)

**Purpose:**
Render controlled inputs, run client-side validation, and call `onSave(data)`.

**Important code (planned):**
```jsx
<form onSubmit={handleSubmit}>
  <input name="first_name" value={form.first_name} onChange={update} required />
  <input name="last_name"  value={form.last_name}  onChange={update} required />
  <input name="phone"      value={form.phone}      onChange={update} />
  {/* country, city, headline, bio (textarea), profile_picture_url */}
  <button type="submit">{mode === "create" ? "Create profile" : "Save"}</button>
</form>
```

**Screenshot:**
![View — edit profile form](screenshots/06-edit-profile.png) *(planned)*
![View — profile form code](screenshots/14-mvc-view-profile-form-code.png) *(planned)*

**Explanation:**
A controlled form is a classic View. It collects input and shows validation
feedback; the actual persistence is delegated to the page → Model.

---

### File (dashboard View)
`frontend/src/pages/CandidateDashboard.jsx` *(NEW)* +
`frontend/src/components/dashboard/{DashboardLayout,DashboardWidgets,DashboardIcons}.jsx` *(NEW)*

**Why it is View:**
The candidate's professional SaaS dashboard — the screen a candidate lands on
after login. It is presentational: it renders the welcome header, status cards,
profile-completion ring, recommended jobs, recent-activity timeline and
quick-action tiles inside the shared `DashboardLayout` shell. The shared shell +
widgets + icons are reusable View pieces (also used by the recruiter dashboard in
Sprint 4).

**Purpose:**
Replace the old placeholder dashboard with a polished, brand-consistent candidate
home, designed in Stitch first (see `STITCH_DESIGN.md`). The nav/quick-action
click handlers and logout are the inline Controller part.

**Important code:**
```jsx
// CandidateDashboard.jsx — declarative sections fed by placeholder data
<DashboardLayout title="Dashboard" subtitle="Candidate" nav={nav}
  mobileNav={mobileNav} user={user} onNavigate={(i) => go(i.key)} onLogout={onLogout}>
  <WelcomeSection /> <StatRow STATS /> <CompletionCard percent={75} />
  <RecommendedJobs /> <RecentActivity /> <QuickActions />
</DashboardLayout>
```

**Screenshot:**
![View — Candidate Dashboard (Stitch desktop)](screenshots/18-candidate-dashboard-desktop.png)
![View — Candidate Dashboard (Stitch mobile)](screenshots/19-candidate-dashboard-mobile.png)

**Explanation:**
A View composed from shared presentational widgets. All data is passed in as
props/placeholder constants; no data access happens here — keeping it a pure View.

---

## Controller Files

### File
`backend/app/routers/candidate.py` *(NEW)*

**Why it is Controller:**
A FastAPI router — receives the HTTP request, applies the auth/role guards,
validates with schemas, delegates to the service, shapes the response.

**Purpose:**
`GET/POST/PUT /candidate/profile` (own) and `GET /candidate/profile/{id}`.

**Important code (planned):**
```python
router = APIRouter(prefix="/candidate", tags=["Candidate"])
candidate_only = require_role("candidate")

@router.get("/profile", response_model=CandidateProfileOut)
def get_my_profile(user: User = Depends(candidate_only), db: Session = Depends(get_db)):
    profile = candidate_service.get_profile_by_user(db, user.id)
    if not profile: raise HTTPException(404, "Profile not found")
    return profile

@router.post("/profile", response_model=CandidateProfileOut, status_code=201)
def create_my_profile(data: CandidateProfileCreate,
                      user: User = Depends(candidate_only), db: Session = Depends(get_db)):
    return candidate_service.create_profile(db, user.id, data)
```

**Screenshot:**
![Controller — candidate router](screenshots/15-mvc-controller-candidate-router-code.png) *(planned)*
![Controller — create profile in Swagger](screenshots/03-create-profile-api.png) *(planned)*

**Explanation:**
The router owns no data and no rules — it wires the request to the service and
schema. Ownership comes from `user.id` (the token), never the client.

---

### File
`backend/app/services/candidate_service.py` *(NEW)*

**Why it is Controller:**
The business-logic layer the router delegates to: existence checks (409/404),
ownership, and persistence.

**Purpose:**
`get_profile_by_user`, `get_profile_by_id`, `create_profile`, `update_profile`.

**Important code (planned):**
```python
def create_profile(db, user_id, data):
    if get_profile_by_user(db, user_id):
        raise HTTPException(409, "Profile already exists")
    profile = CandidateProfile(user_id=user_id, **data.model_dump(exclude_unset=True))
    db.add(profile); db.commit(); db.refresh(profile)
    return profile

def update_profile(db, user_id, data):
    profile = get_profile_by_user(db, user_id)
    if not profile:
        raise HTTPException(404, "Profile not found")
    for k, v in data.model_dump(exclude_unset=True).items():
        setattr(profile, k, v)
    db.commit(); db.refresh(profile)
    return profile
```

**Screenshot:**
![Controller — candidate service](screenshots/16-mvc-controller-candidate-service-code.png) *(planned)*

**Explanation:**
This is the "coordinate logic" part of the Controller: it enforces the rules and
uses the Model (`CandidateProfile`) to read/write, keeping the router thin.

---

### File (reused Controller)
`backend/app/core/deps.py` — `require_role("candidate")`

**Why it is Controller:**
Request-gating dependency that enforces the candidate role before the endpoint
runs. Written in Sprint 2, reused here unchanged.

**Important code (reused):**
```python
def require_role(*allowed_roles):
    def checker(current_user: User = Depends(get_current_user)) -> User:
        if current_user.role not in allowed_roles:
            raise HTTPException(403, "Insufficient permissions")
        return current_user
    return checker
```

**Screenshot:**
![Controller — role guard (reused)](screenshots/17-mvc-controller-deps-reused-code.png) *(planned)*

**Explanation:**
Sprint 2 built the guard "for later sprints" — Sprint 3 is that later sprint. No
new code, just composition.

---

### File (frontend Controller)
`frontend/src/App.jsx` *(EDIT)* + `frontend/src/pages/Dashboard.jsx` *(EDIT)*

**Why it is Controller:**
Routing (URL → View) and navigation are control logic. `App.jsx` adds the
protected `/candidate/profile` route; `Dashboard.jsx` is now a **role dispatcher**
— it reads the user's role from the AuthContext Model and renders the matching
role dashboard (candidate → `CandidateDashboard`, recruiter → `RecruiterDashboard`).
The candidate's "My Profile" navigation now lives inside `CandidateDashboard`'s
sidebar nav + "Edit Profile" quick action (its `go("profile")` handler).

**Important code:**
```jsx
// App.jsx — single protected entry point
<Route path="/candidate/profile"
       element={<RequireAuth><CandidateProfilePage /></RequireAuth>} />
<Route path="/dashboard"
       element={<RequireAuth><Dashboard /></RequireAuth>} />

// Dashboard.jsx — dispatch by role
if (user?.role === "candidate") return <CandidateDashboard />;
if (user?.role === "recruiter") return <RecruiterDashboard />;

// CandidateDashboard.jsx — nav handler routes "My Profile"/"Edit Profile"
const go = (key) => navigate({ dashboard: "/dashboard", profile: "/candidate/profile" }[key]);
```

**Screenshot:**
![Controller — Candidate Dashboard (role-dispatched home)](screenshots/18-candidate-dashboard-desktop.png)

**Explanation:**
`RequireAuth` (Sprint 2 Controller) guards the routes; the dispatcher gives every
role its **own** dashboard from one `/dashboard` entry, and the candidate
dashboard's nav handler is what gets the candidate to their profile.

---

## MVC Flow

End-to-end: a candidate opens the dashboard and creates a profile.

```
VIEW            Dashboard.jsx  (candidate clicks "My Profile")
  | onClick handler (Controller) -> navigate("/candidate/profile")
  v
CONTROLLER (fe) App.jsx route + RequireAuth  -> renders CandidateProfile page
  |
  v
MODEL (fe)      candidateApi.getMyProfile()  --> GET /candidate/profile
  |                                              (404 -> create mode)
  v
VIEW            CandidateProfileForm  (candidate fills fields, submits)
  | onSubmit handler (Controller) -> onSave(data)
  v
MODEL (fe)      candidateApi.createProfile(data)  --> POST /candidate/profile
  |
  v
CONTROLLER (be) routers/candidate.py  (require_role "candidate")
  | delegates ->
  v
CONTROLLER (be) candidate_service.create_profile()  (409 if exists)
  |
  v
MODEL (be)      CandidateProfile ORM  --> INSERT candidate_profiles (Supabase)
  |
  v  returns CandidateProfileOut (Model schema)
CONTROLLER (be) responds 201
  |
  v
VIEW            CandidateProfile page switches to EDIT mode, shows saved profile
```

**One-line summary:** the **View** collects profile input, a **Controller**
checks the role and coordinates, the **Model** stores it, and the **View** shows
the saved result — the same MVC path as Sprint 2, now for the candidate profile.

> **MVC flow diagram screenshot:** `screenshots/08-mvc-flow-candidate.png` *(planned, STEP 8)*
