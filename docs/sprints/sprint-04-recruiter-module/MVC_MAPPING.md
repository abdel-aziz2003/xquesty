# MVC Chapter — Sprint 4: Recruiter Module

## Sprint title
**Sprint 04 — Recruiter Module** (a recruiter creates and manages a recruiter
profile: `recruiter_profiles` table, `/recruiter/profile` CRUD API, React profile
page wired into the dashboard).

## MVC Overview

Sprint 4 mirrors Sprint 3 for the recruiter role: one feature across all three
MVC layers, on both sides, reusing the Sprint 2 auth plumbing.

| Layer | Question | Sprint 4 files |
|-------|----------|----------------|
| **Model** | *What is the data and how is it stored/shaped?* | `models/recruiter.py`, `schemas/recruiter.py`, the Alembic migration — plus, on the frontend, `services/recruiterApi.js` |
| **View** | *What does the user see?* | `pages/RecruiterProfile.jsx`, `components/recruiter/RecruiterProfileForm.jsx` — plus the **Recruiter Dashboard**: `pages/RecruiterDashboard.jsx` and the shared `components/dashboard/` shell (`DashboardLayout.jsx`, `DashboardWidgets.jsx`, `DashboardIcons.jsx`) |
| **Controller** | *What receives the request and coordinates logic?* | `routers/recruiter.py`, `services/recruiter_service.py`, `core/deps.py` (reused), `main.py` — plus, on the frontend, the form `onSubmit` handler, the `/recruiter/profile` route in `App.jsx`, and the **role dispatcher** `pages/Dashboard.jsx` (routes a recruiter to `RecruiterDashboard`) with the dashboard's inline nav/quick-action handlers |

---

## Model Files

### File
`backend/app/models/recruiter.py`

**Why it is Model:**
A SQLAlchemy ORM class mapping Python objects to the `recruiter_profiles` table —
the persistent data structure. No HTTP, no UI.

**Purpose:**
Define the table: UUID `id`, one-to-one `user_id` FK, and the recruiter fields
(`position`, `department`, …).

**Important code:**
```python
class RecruiterProfile(Base):
    __tablename__ = "recruiter_profiles"
    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=uuid.uuid4)
    user_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("users.id", ondelete="CASCADE"),
        unique=True, nullable=False, index=True,
    )
    first_name: Mapped[str] = mapped_column(String(100), nullable=False)
    last_name:  Mapped[str] = mapped_column(String(100), nullable=False)
    position:   Mapped[str | None] = mapped_column(String(150))
    department: Mapped[str | None] = mapped_column(String(150))
    bio:        Mapped[str | None] = mapped_column(Text)
    user = relationship("User", back_populates="recruiter_profile")
```

**Screenshot:**
![Model — RecruiterProfile model](screenshots/09-mvc-model-recruiter-model-code.png)

**Explanation:**
`unique=True` on `user_id` makes the relationship one-to-one. `position` and
`department` are the recruiter-specific columns that distinguish this from a
candidate profile.

---

### File
`backend/app/schemas/recruiter.py`

**Why it is Model:**
Pydantic schemas — data-shape definitions that validate data crossing the API
boundary. Model layer, separate from the table.

**Purpose:**
`RecruiterProfileCreate` (first/last required), `RecruiterProfileUpdate` (partial),
`RecruiterProfileOut` (response).

**Important code:**
```python
class RecruiterProfileCreate(BaseModel):
    first_name: str = Field(min_length=1, max_length=100)
    last_name:  str = Field(min_length=1, max_length=100)
    phone:      str | None = Field(default=None, max_length=20)
    position:   str | None = Field(default=None, max_length=150)
    department: str | None = Field(default=None, max_length=150)
    bio:        str | None = Field(default=None, max_length=2000)

    @field_validator("phone")
    @classmethod
    def check_phone(cls, v): ...
```

**Screenshot:**
![Model — recruiter schemas](screenshots/10-mvc-model-recruiter-schemas-code.png)

**Explanation:**
Three schemas separate strict create, lenient partial update, and safe output —
the same input/output discipline used throughout XQuesty.

---

### File
`backend/alembic/versions/141bf9bea204_create_recruiter_profiles_table.py`

**Why it is Model:**
A migration physically creates the table the model maps to.

**Purpose:**
`op.create_table("recruiter_profiles", ...)` with unique `user_id`, FK to
`users`, NOT NULL names.

**Important code:**
```python
op.create_table(
    "recruiter_profiles",
    sa.Column("id", sa.Uuid(), nullable=False),
    sa.Column("user_id", sa.Integer(), nullable=False),
    sa.Column("first_name", sa.String(100), nullable=False),
    # ... position, department, bio, timestamps ...
    sa.ForeignKeyConstraint(["user_id"], ["users.id"], ondelete="CASCADE"),
    sa.PrimaryKeyConstraint("id"),
)
op.create_index("ix_recruiter_profiles_user_id", "recruiter_profiles", ["user_id"], unique=True)
```

**Screenshot:**
![Model — migration](screenshots/11-mvc-model-recruiter-migration-code.png)
![Model — recruiter_profiles table (live Supabase)](screenshots/01-recruiter-table.png)

**Explanation:**
Model first (the class), then the migration turns that shape into a real table via
`DIRECT_URL`.

---

### File (frontend Model)
`frontend/src/services/recruiterApi.js`

**Why it is Model:**
The API client — how the frontend fetches/sends recruiter data. Reuses the Sprint
2 axios instance, so auth/refresh are inherited. Data-access layer, no UI.

**Purpose:**
`getMyProfile()`, `createProfile(data)`, `updateProfile(data)`.

**Important code:**
```js
import api from "./authApi"; // axios with Bearer + refresh interceptors
export const getMyProfile  = ()  => api.get("/recruiter/profile").then(r => r.data);
export const createProfile = (d) => api.post("/recruiter/profile", d).then(r => r.data);
export const updateProfile = (d) => api.put("/recruiter/profile", d).then(r => r.data);
```

**Screenshot:**
![Model — recruiterApi client](screenshots/12-mvc-model-recruiterapi-code.png)

**Explanation:**
Views never call axios directly — they go through this Model, which reuses the
token handling written in Sprint 2.

---

## View Files

### File
`frontend/src/pages/RecruiterProfile.jsx`

**Why it is View:**
The screen the recruiter sees to manage their profile. Its mode-selection effect
is a small Controller part.

**Purpose:**
Fetch the profile; choose create (404) / edit (200); render the form; call
create/update on save.

**Important code:**
```jsx
useEffect(() => {
  getMyProfile()
    .then((p) => { setProfile(p); setMode("edit"); })
    .catch((e) => { if (e.response?.status === 404) setMode("create"); });
}, []);
const onSave = (data) =>
  (mode === "create" ? createProfile(data) : updateProfile(data))
    .then((p) => { setProfile(p); setMode("edit"); setJustSaved(true); });
```

**Screenshot:**
![View — profile page empty (create)](screenshots/04-profile-page-empty.png)
![View — profile page saved (edit)](screenshots/06-edit-profile.png)

**Explanation:**
One page serves both create and edit; only the Model call differs.

---

### File
`frontend/src/components/recruiter/RecruiterProfileForm.jsx`

**Why it is View:**
The form the recruiter fills in — inputs for every field plus inline errors. Its
`onSubmit` is the inline Controller handler.

**Purpose:**
Render controlled inputs, run client-side validation, call `onSave(data)`.

**Important code:**
```jsx
<form onSubmit={handleSubmit}>
  <input name="first_name" value={form.first_name} onChange={update} required />
  <input name="last_name"  value={form.last_name}  onChange={update} required />
  <input name="position"   value={form.position}   onChange={update} />
  <input name="department" value={form.department} onChange={update} />
  <button type="submit">{mode === "create" ? "Create profile" : "Save changes"}</button>
</form>
```

**Screenshot:**
![View — filled form](screenshots/05-profile-page-filled.png)
![View — profile form code](screenshots/14-mvc-view-profile-form-code.png)

**Explanation:**
A controlled form is a classic View; persistence is delegated to the page → Model.

---

### File (dashboard View)
`frontend/src/pages/RecruiterDashboard.jsx` *(NEW)* +
`frontend/src/components/dashboard/{DashboardLayout,DashboardWidgets,DashboardIcons}.jsx` *(shared)*

**Why it is View:**
The recruiter's professional SaaS dashboard — the screen a recruiter lands on
after login. It renders the welcome header, active-jobs stat cards, the candidate
pipeline kanban preview, the company-profile completion ring, the recent
applications list and quick-action tiles inside the shared `DashboardLayout`
shell. The shell + widgets + icons are the **same** reusable View pieces the
candidate dashboard uses (Sprint 3) — only the nav, data and section composition
differ.

**Purpose:**
Replace the old placeholder dashboard with a polished recruiter home, designed in
Stitch first (see `STITCH_DESIGN.md`). The nav/quick-action handlers and logout
are the inline Controller part.

**Important code:**
```jsx
// RecruiterDashboard.jsx — sidebar gains a "+ Post a Job" CTA via sidebarCta
<DashboardLayout title="Dashboard" subtitle="Recruiter" nav={nav} mobileNav={mobileNav}
  sidebarCta={{ label: "Post a Job", onClick: () => go("postings") }}
  user={user} onNavigate={(i) => go(i.key)} onLogout={onLogout}>
  <WelcomeSection /> <StatRow STATS /> <CandidatePipeline />
  <CompletionCard percent={60} /> <RecentApplications /> <QuickActions />
</DashboardLayout>
```

**Screenshot:**
![View — Recruiter Dashboard (Stitch desktop)](screenshots/18-recruiter-dashboard-desktop.png)
![View — Recruiter Dashboard (Stitch mobile)](screenshots/19-recruiter-dashboard-mobile.png)

**Explanation:**
A View composed from shared presentational widgets, fed entirely by
props/placeholder constants — no data access here, keeping it a pure View.

---

## Controller Files

### File
`backend/app/routers/recruiter.py`

**Why it is Controller:**
A FastAPI router — receives requests, applies the role guard, validates with
schemas, delegates to the service, shapes the response.

**Purpose:**
`GET/POST/PUT /recruiter/profile`, all recruiter-only.

**Important code:**
```python
router = APIRouter(prefix="/recruiter", tags=["Recruiter"])
recruiter_only = require_role("recruiter")

@router.post("/profile", response_model=RecruiterProfileOut, status_code=201)
def create_my_profile(data: RecruiterProfileCreate,
                      current_user: User = Depends(recruiter_only),
                      db: Session = Depends(get_db)):
    return recruiter_service.create_profile(db, current_user.id, data)
```

**Screenshot:**
![Controller — recruiter router](screenshots/15-mvc-controller-recruiter-router-code.png)
![Controller — create profile in Swagger](screenshots/03-create-profile-api.png)

**Explanation:**
The router owns no data and no rules — it wires the request to the service and
schema. Ownership comes from `current_user.id` (the token).

---

### File
`backend/app/services/recruiter_service.py`

**Why it is Controller:**
The business-logic layer the router delegates to: existence checks (409/404) and
persistence.

**Purpose:**
`get_profile_by_user`, `create_profile`, `update_profile`.

**Important code:**
```python
def create_profile(db, user_id, data):
    if get_profile_by_user(db, user_id):
        raise HTTPException(409, "Profile already exists. Use PUT to update it.")
    profile = RecruiterProfile(user_id=user_id, **data.model_dump(exclude_unset=True))
    db.add(profile); db.commit(); db.refresh(profile)
    return profile
```

**Screenshot:**
![Controller — recruiter service](screenshots/16-mvc-controller-recruiter-service-code.png)

**Explanation:**
The "coordinate logic" part of the Controller: enforces rules and uses the Model
to persist, keeping the router thin.

---

### File (reused Controller)
`backend/app/core/deps.py` — `require_role("recruiter")`

**Why it is Controller:**
Request-gating dependency that enforces the recruiter role. Written in Sprint 2,
reused unchanged.

**Important code:**
```python
def require_role(*allowed_roles):
    def checker(current_user: User = Depends(get_current_user)) -> User:
        if current_user.role not in allowed_roles:
            raise HTTPException(403, "Insufficient permissions")
        return current_user
    return checker
```

**Screenshot:**
![Controller — role guard (reused)](screenshots/17-mvc-controller-deps-reused-code.png)

**Explanation:**
Same guard the candidate module uses — composition, not new code.

---

### File (frontend Controller)
`frontend/src/App.jsx` *(EDIT)* + `frontend/src/pages/Dashboard.jsx` *(EDIT)*

**Why it is Controller:**
Routing (URL → View) and navigation are control logic. `App.jsx` adds the
protected `/recruiter/profile` route; `Dashboard.jsx` is now a **role dispatcher**
that renders `RecruiterDashboard` for a recruiter (and `CandidateDashboard` for a
candidate). The recruiter's "Company / Manage Company" navigation now lives inside
`RecruiterDashboard`'s sidebar nav + quick action (its `go("company")` handler →
`/recruiter/profile`).

**Important code:**
```jsx
// App.jsx — single protected entry point
<Route path="/recruiter/profile"
       element={<RequireAuth><RecruiterProfilePage /></RequireAuth>} />
<Route path="/dashboard"
       element={<RequireAuth><Dashboard /></RequireAuth>} />

// Dashboard.jsx — dispatch by role
if (user?.role === "recruiter") return <RecruiterDashboard />;
if (user?.role === "candidate") return <CandidateDashboard />;

// RecruiterDashboard.jsx — nav handler routes "Company"/"Manage Company"
const go = (key) => navigate({ dashboard: "/dashboard", company: "/recruiter/profile" }[key]);
```

**Screenshot:**
![Controller — Recruiter Dashboard (role-dispatched home)](screenshots/18-recruiter-dashboard-desktop.png)

**Explanation:**
`RequireAuth` guards the routes; the dispatcher gives every role its **own**
dashboard from one `/dashboard` entry, and the recruiter dashboard's nav handler
is what gets the recruiter to their (company) profile.

---

## MVC Flow

End-to-end: a recruiter opens the dashboard and creates a profile.

```
VIEW            Dashboard.jsx  (recruiter clicks "My Recruiter Profile")
  | onClick handler (Controller) -> navigate("/recruiter/profile")
  v
CONTROLLER (fe) App.jsx route + RequireAuth -> renders RecruiterProfile page
  v
MODEL (fe)      recruiterApi.getMyProfile()  --> GET /recruiter/profile (404 -> create)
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
```

> **MVC flow diagram screenshot:** ![MVC flow](screenshots/08-mvc-flow-recruiter.png)

**One-line summary:** the **View** collects recruiter input, a **Controller**
checks the role and coordinates, the **Model** stores it, and the **View** shows
the saved result — the candidate-module pattern, applied to recruiters.
