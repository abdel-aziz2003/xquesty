# MVC Chapter — Sprint 5: Company Module

## Sprint title
**Sprint 05 — Company Module** (a recruiter creates and manages a company profile:
`company_profiles` table, `/company/profile` CRUD API, React Company Profile page
wired into the recruiter dashboard).

> **Design-stage mapping.** This sprint is documented *before* the code is written.
> The "Important code" blocks below are the **intended** design; code screenshots
> are marked *planned* and rendered at STEP 8. After implementation this file and
> the screenshots reflect the real files.

## MVC Overview

Sprint 5 reuses the Sprint 2 auth plumbing and the Sprint 4 recruiter role, and
adds one feature across all three MVC layers, on both sides.

| Layer | Question | Sprint 5 files |
|-------|----------|----------------|
| **Model** | *What is the data and how is it stored/shaped?* | `models/company.py`, `schemas/company.py`, the Alembic migration — plus, on the frontend, `services/companyApi.js` |
| **View** | *What does the user see?* | `pages/CompanyProfile.jsx`, `components/company/CompanyProfileForm.jsx` (rendered inside the shared `components/dashboard/` shell) |
| **Controller** | *What receives the request and coordinates logic?* | `routers/company.py`, `services/company_service.py`, `core/deps.py` (reused), `main.py` — plus, on the frontend, the form `onSubmit` handler, the `/company/profile` route in `App.jsx`, and the RecruiterDashboard "Company"/"Manage Company" navigation |

---

## Model Files

### File
`backend/app/models/company.py` *(NEW)*

**Why it is Model:**
A SQLAlchemy ORM class mapping Python objects to the `company_profiles` table —
the persistent data structure for a company. No HTTP, no UI.

**Purpose:**
Define the table: UUID `id`, one-to-one `recruiter_id` FK, and the company fields.

**Important code (planned):**
```python
import uuid
from sqlalchemy import ForeignKey, String, Text, DateTime, func, Uuid, Integer
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.core.database import Base

class CompanyProfile(Base):
    __tablename__ = "company_profiles"
    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=uuid.uuid4)
    recruiter_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("users.id", ondelete="CASCADE"),
        unique=True, nullable=False, index=True,
    )
    company_name: Mapped[str] = mapped_column(String(200), nullable=False)
    industry:     Mapped[str | None] = mapped_column(String(100))
    website:      Mapped[str | None] = mapped_column(String(500))
    location:     Mapped[str | None] = mapped_column(String(200))
    company_size: Mapped[str | None] = mapped_column(String(50))
    description:  Mapped[str | None] = mapped_column(Text)
    logo_url:     Mapped[str | None] = mapped_column(String(500))
    linkedin_url: Mapped[str | None] = mapped_column(String(500))
    created_at: Mapped[...] = mapped_column(DateTime(timezone=True), server_default=func.now())
    updated_at: Mapped[...] = mapped_column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())
    recruiter = relationship("User", back_populates="company_profile")
```

**Screenshot:**
![Model — CompanyProfile model](screenshots/10-mvc-model-company-model-code.png) *(planned, STEP 8)*

**Why UUID id + integer recruiter_id:** the company's own id is a non-sequential
UUID (jobs will reference it in Sprint 6); `recruiter_id` is an integer to match
`users.id`. `unique=True` on `recruiter_id` makes the relationship one-to-one.

---

### File
`backend/app/schemas/company.py` *(NEW)*

**Why it is Model:**
Pydantic schemas — data-shape definitions that validate data crossing the API
boundary. Model layer, separate from the table.

**Purpose:**
`CompanyProfileCreate` (company_name required), `CompanyProfileUpdate` (all
optional, partial PUT), `CompanyProfileOut` (response, incl. id/timestamps).

**Important code (planned):**
```python
import re
from pydantic import BaseModel, ConfigDict, Field, field_validator
URL_RE = re.compile(r"^https?://", re.IGNORECASE)
SIZES = {"1-10", "11-50", "51-200", "201-500", "501-1000", "1000+"}

class CompanyProfileCreate(BaseModel):
    company_name: str = Field(min_length=1, max_length=200)
    industry:     str | None = Field(default=None, max_length=100)
    website:      str | None = Field(default=None, max_length=500)
    location:     str | None = Field(default=None, max_length=200)
    company_size: str | None = Field(default=None, max_length=50)
    description:  str | None = Field(default=None, max_length=5000)
    logo_url:     str | None = Field(default=None, max_length=500)
    linkedin_url: str | None = Field(default=None, max_length=500)

    @field_validator("website", "logo_url", "linkedin_url")
    @classmethod
    def check_url(cls, v):
        if v and not URL_RE.match(v):
            raise ValueError("Must be an http(s) URL")
        return v

    @field_validator("company_size")
    @classmethod
    def check_size(cls, v):
        if v and v not in SIZES:
            raise ValueError(f"company_size must be one of {sorted(SIZES)}")
        return v

class CompanyProfileUpdate(BaseModel):
    # same fields, all Optional -> partial update
    ...

class CompanyProfileOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: uuid.UUID
    recruiter_id: int
    company_name: str
    # ... optional fields + created_at/updated_at
```

**Screenshot:**
![Model — company schemas](screenshots/11-mvc-model-company-schemas-code.png) *(planned)*

**Explanation:**
Three schemas separate strict create, lenient partial update, and safe output —
the same input/output discipline used for candidate/recruiter profiles.

---

### File
`backend/alembic/versions/xxxx_create_company_profiles_table.py` *(NEW, generated)*

**Why it is Model:**
A migration physically creates the table the model maps to.

**Purpose:**
`op.create_table("company_profiles", ...)` with the unique `recruiter_id`, FK to
`users`, and NOT NULL `company_name`.

**Important code (planned, auto-generated then reviewed):**
```python
op.create_table(
    "company_profiles",
    sa.Column("id", sa.Uuid(), primary_key=True),
    sa.Column("recruiter_id", sa.Integer(), nullable=False),
    sa.Column("company_name", sa.String(200), nullable=False),
    # ... industry, website, location, company_size, description, logo_url, linkedin_url, timestamps ...
    sa.ForeignKeyConstraint(["recruiter_id"], ["users.id"], ondelete="CASCADE"),
    sa.PrimaryKeyConstraint("id"),
)
op.create_index("ix_company_profiles_recruiter_id", "company_profiles", ["recruiter_id"], unique=True)
```

**Screenshot:**
![Model — migration](screenshots/12-mvc-model-company-migration-code.png) *(planned)*
![Model — company_profiles table](screenshots/01-company-table.png) *(planned — live)*

**Explanation:**
Model first (the class), then the migration turns that shape into a real table via
`DIRECT_URL`.

---

### File (frontend Model)
`frontend/src/services/companyApi.js` *(NEW)*

**Why it is Model:**
The API client — how the frontend fetches/sends company data. Reuses the Sprint 2
axios instance, so auth/refresh are inherited. Data-access layer, no UI.

**Purpose:**
`getMyCompany()`, `createCompany(data)`, `updateCompany(data)`, `getCompanyById(id)`.

**Important code (planned):**
```js
import api from "./authApi"; // axios with Bearer + refresh interceptors
export const getMyCompany   = ()   => api.get("/company/profile").then(r => r.data);
export const createCompany  = (d)  => api.post("/company/profile", d).then(r => r.data);
export const updateCompany  = (d)  => api.put("/company/profile", d).then(r => r.data);
export const getCompanyById = (id) => api.get(`/company/profile/${id}`).then(r => r.data);
```

**Screenshot:**
![Model — companyApi client](screenshots/13-mvc-model-companyapi-code.png) *(planned)*

**Explanation:**
Views never call axios directly — they go through this Model, which reuses the
token handling from Sprint 2.

---

## View Files

### File
`frontend/src/pages/CompanyProfile.jsx` *(NEW)*

**Why it is View:**
The screen the recruiter sees to manage their company. It loads the data and
renders the company header + form (its mode-selection effect is a small Controller
part). Rendered inside the shared recruiter `DashboardLayout` shell (sidebar).

**Purpose:**
On mount, fetch the company; choose **create** (404) or **edit** (200) mode;
render the header + `CompanyProfileForm`; call create/update on save.

**Important code (planned):**
```jsx
const [company, setCompany] = useState(null);
const [mode, setMode] = useState("loading");
useEffect(() => {
  getMyCompany()
    .then((c) => { setCompany(c); setMode("edit"); })
    .catch((e) => { if (e.response?.status === 404) setMode("create"); });
}, []);
const onSave = (data) =>
  (mode === "create" ? createCompany(data) : updateCompany(data))
    .then((c) => { setCompany(c); setMode("edit"); });
```

**Screenshot:**
![View — company page empty (create)](screenshots/03-company-profile-empty.png) *(planned)*
![View — company saved (edit)](screenshots/05-company-edit.png) *(planned)*

**Explanation:**
One page serves both create and edit — only the Model call differs. The page
presents; the Model does the work.

---

### File
`frontend/src/components/company/CompanyProfileForm.jsx` *(NEW)*

**Why it is View:**
The form the recruiter fills in — inputs for every field plus inline error
display. (Its `onSubmit` is the inline Controller handler.)

**Purpose:**
Render controlled inputs (company_size as a `<select>`), run client-side
validation, and call `onSave(data)`.

**Important code (planned):**
```jsx
<form onSubmit={handleSubmit}>
  <input name="company_name" value={form.company_name} onChange={update} required />
  <input name="industry"     value={form.industry}     onChange={update} />
  <input name="website"      value={form.website}      onChange={update} />
  <input name="location"     value={form.location}     onChange={update} />
  <select name="company_size" value={form.company_size} onChange={update}>
    {["1-10","11-50","51-200","201-500","501-1000","1000+"].map(s => <option key={s}>{s}</option>)}
  </select>
  <textarea name="description" value={form.description} onChange={update} />
  <input name="logo_url"     value={form.logo_url}     onChange={update} />
  <input name="linkedin_url" value={form.linkedin_url} onChange={update} />
  <button type="submit">{mode === "create" ? "Create company" : "Save changes"}</button>
</form>
```

**Screenshot:**
![View — company form filled](screenshots/04-company-profile-filled.png) *(planned)*
![View — company form code](screenshots/15-mvc-view-company-form-code.png) *(planned)*

**Explanation:**
A controlled form is a classic View; persistence is delegated to the page → Model.

---

## Controller Files

### File
`backend/app/routers/company.py` *(NEW)*

**Why it is Controller:**
A FastAPI router — receives the HTTP request, applies the auth/role guards,
validates with schemas, delegates to the service, shapes the response.

**Purpose:**
`GET/POST/PUT /company/profile` (own) and `GET /company/profile/{id}`.

**Important code (planned):**
```python
router = APIRouter(prefix="/company", tags=["Company"])
recruiter_only = require_role("recruiter")

@router.get("/profile", response_model=CompanyProfileOut)
def get_my_company(user: User = Depends(recruiter_only), db: Session = Depends(get_db)):
    company = company_service.get_company_by_recruiter(db, user.id)
    if not company: raise HTTPException(404, "Company profile not found")
    return company

@router.post("/profile", response_model=CompanyProfileOut, status_code=201)
def create_my_company(data: CompanyProfileCreate,
                      user: User = Depends(recruiter_only), db: Session = Depends(get_db)):
    return company_service.create_company(db, user.id, data)

@router.get("/profile/{company_id}", response_model=CompanyProfileOut)
def get_company(company_id: uuid.UUID,
                user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    company = company_service.get_company_by_id(db, company_id)
    if not company: raise HTTPException(404, "Company profile not found")
    return company
```

**Screenshot:**
![Controller — company router](screenshots/16-mvc-controller-company-router-code.png) *(planned)*
![Controller — Company endpoints in Swagger](screenshots/02-company-api.png) *(planned)*

**Explanation:**
The router owns no data and no rules — it wires the request to the service and
schema. Ownership comes from `user.id` (the token), never the client. `GET /{id}`
uses only `get_current_user` so any authenticated user can read a company.

---

### File
`backend/app/services/company_service.py` *(NEW)*

**Why it is Controller:**
The business-logic layer the router delegates to: existence checks (409/404),
ownership, and persistence.

**Purpose:**
`get_company_by_recruiter`, `get_company_by_id`, `create_company`, `update_company`.

**Important code (planned):**
```python
def create_company(db, recruiter_id, data):
    if get_company_by_recruiter(db, recruiter_id):
        raise HTTPException(409, "Company profile already exists. Use PUT to update it.")
    company = CompanyProfile(recruiter_id=recruiter_id, **data.model_dump(exclude_unset=True))
    db.add(company); db.commit(); db.refresh(company)
    return company

def update_company(db, recruiter_id, data):
    company = get_company_by_recruiter(db, recruiter_id)
    if not company:
        raise HTTPException(404, "Company profile not found")
    for k, v in data.model_dump(exclude_unset=True).items():
        setattr(company, k, v)
    db.commit(); db.refresh(company)
    return company
```

**Screenshot:**
![Controller — company service](screenshots/17-mvc-controller-company-service-code.png) *(planned)*

**Explanation:**
The "coordinate logic" part of the Controller: it enforces the rules (one company
per recruiter) and uses the Model to read/write, keeping the router thin.

---

### File (reused Controller)
`backend/app/core/deps.py` — `require_role("recruiter")`

**Why it is Controller:**
Request-gating dependency that enforces the recruiter role before the endpoint
runs. Written in Sprint 2, reused unchanged (also used by the recruiter module).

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
![Controller — role guard (reused)](screenshots/18-mvc-controller-deps-reused-code.png) *(planned)*

**Explanation:**
Same guard the recruiter module uses — composition, not new code.

---

### File (frontend Controller)
`frontend/src/App.jsx` *(EDIT)* + `frontend/src/pages/RecruiterDashboard.jsx` *(EDIT)*

**Why it is Controller:**
Routing (URL → View) and navigation are control logic. `App.jsx` adds the
protected `/company/profile` route; the recruiter dashboard repoints its
"Company" nav item and "Manage Company" quick action to `/company/profile` — the
**"My Company"** navigation.

**Important code (planned):**
```jsx
// App.jsx
<Route path="/company/profile"
       element={<RequireAuth><CompanyProfilePage /></RequireAuth>} />

// RecruiterDashboard.jsx — repoint the company destinations
const go = (key) => navigate({
  dashboard: "/dashboard",
  company:   "/company/profile",     // was /recruiter/profile
}[key]);
```

**Screenshot:**
![Controller — dashboard "Company" link](screenshots/06-company-dashboard-link.png) *(planned)*

**Explanation:**
`RequireAuth` (Sprint 2 Controller) guards the new route; the dashboard nav is the
navigation handler that gets the recruiter to their company.

---

## MVC Flow

End-to-end: a recruiter opens the dashboard and creates a company.

```
VIEW            RecruiterDashboard  (recruiter clicks "Company")
  | onClick handler (Controller) -> navigate("/company/profile")
  v
CONTROLLER (fe) App.jsx route + RequireAuth -> renders CompanyProfile page
  |
  v
MODEL (fe)      companyApi.getMyCompany()  --> GET /company/profile
  |                                            (404 -> create mode)
  v
VIEW            CompanyProfileForm  (recruiter fills fields, submits)
  | onSubmit handler (Controller) -> onSave(data)
  v
MODEL (fe)      companyApi.createCompany(data)  --> POST /company/profile
  |
  v
CONTROLLER (be) routers/company.py  (require_role "recruiter")
  | delegates ->
  v
CONTROLLER (be) company_service.create_company()  (409 if exists)
  |
  v
MODEL (be)      CompanyProfile ORM  --> INSERT company_profiles (Supabase)
  |
  v  returns CompanyProfileOut (Model schema)
CONTROLLER (be) responds 201
  |
  v
VIEW            CompanyProfile page -> EDIT mode, shows the saved company header
```

> **MVC flow diagram screenshot:** `screenshots/08-company-mvc-flow.png` *(planned, STEP 8)*

**One-line summary:** the **View** collects company input, a **Controller** checks
the recruiter role and coordinates, the **Model** stores it, and the **View**
shows the saved company — the candidate/recruiter-profile pattern, applied to the
company entity that future jobs will belong to.
