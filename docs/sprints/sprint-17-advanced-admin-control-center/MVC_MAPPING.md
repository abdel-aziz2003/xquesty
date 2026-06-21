# MVC Chapter — Sprint 17: Advanced Admin Control Center (planned map)

> Design-stage map. Screenshots and final file confirmation are added during
> STEP 6 after implementation. Layer assignments follow the project convention.

## Model
| File | Role |
|------|------|
| `models/admin_profile.py` | AdminProfile ORM (`admin_profiles`) |
| `models/api_key.py` | ApiKey ORM (`api_keys`, encrypted) |
| `models/user.py` (edit) | + `disabled_at`, `disabled_reason` |
| `models/candidate.py` (edit) | + `gender` |
| `schemas/admin_user.py` | user detail/create/update/password/status |
| `schemas/admin_profile.py` | my-profile out/update, password change |
| `schemas/api_key.py` | masked out, create/update |
| `schemas/admin_job.py`, `schemas/admin_matching.py` | job detail, matching record |
| migrations ×3 | admin_profiles, api_keys, user/candidate fields |
| **frontend** `services/*Api.js` | adminUsers, adminProfile, adminJobs, adminCompanies, adminMatching, apiKeys |
| **frontend** `utils/avatars.js` | avatar resolution (role/gender/path) |

## View (frontend)
| File | Role |
|------|------|
| `pages/admin/AdminUsersPage.jsx` | users list + filters + search |
| `components/admin/AdminUserEditModal.jsx` | edit/password/status/delete |
| `components/dashboard/ProfileDropdown.jsx` | My Profile / Settings / Logout |
| `components/admin/AdminSettingsLayout.jsx` | settings secondary sidebar |
| `pages/admin/AdminProfilePage.jsx` | my profile + avatar |
| `pages/admin/AdminUsersSettingsPage.jsx` | admin-users management |
| `pages/admin/AdminApiKeysPage.jsx` | API keys (masked) |
| `pages/admin/AdminSecurityPage.jsx` | own password |
| `pages/admin/AdminJobsPage.jsx` / `AdminJobDetailsPage.jsx` | jobs + applicants/matching |
| `pages/admin/AdminCompaniesPage.jsx` / `AdminCompanyDetailsPage.jsx` | companies + detail |
| `pages/admin/AdminMatchingRecordsPage.jsx` | matching records + filters |
| `components/admin/AvatarUpload.jsx` | file + drag/drop + preview |

## Controller
| File | Role |
|------|------|
| `routers/admin_users.py` | `/admin/users`, `/admin/admin-users` |
| `routers/admin_settings.py` | `/admin/me/*`, `/admin/settings/api-keys` |
| `routers/admin_jobs.py` | `/admin/jobs/*` |
| `routers/admin_companies.py` | `/admin/companies/*` |
| `routers/admin_matching.py` | `/admin/matching-records` |
| `services/admin_user_service.py`, `admin_admin_user_service.py` | user + admin-user rules + self-protection |
| `services/admin_profile_service.py` | profile/password/avatar |
| `services/admin_job_service.py`, `admin_company_service.py`, `admin_matching_service.py` | aggregation/CRUD |
| `services/api_key_service.py`, `core/crypto.py` | key CRUD + encrypt/mask |
| `main.py` (edit) | mount routers |
| **frontend** `App.jsx`, `adminChrome.js`, `Dashboard.jsx` dispatch | routes, nav, role dispatch |

## Key flows
```
Users page:  AdminUsersPage -> adminUsersApi.list({role,q}) -> GET /admin/users
             -> admin_user_service.list (EXCLUDES admins) -> rows + resolved avatars
Delete user: AdminUserEditModal (confirm) -> DELETE /admin/users/{id}
             -> service: block self, cascade profiles/applications/cvs
Avatar:      AvatarUpload (preview) -> POST /admin/me/avatar (multipart)
             -> save uploads/avatars/<uuid>; return avatar_path -> /files/avatars/...
API key:     AdminApiKeysPage -> POST /admin/settings/api-keys {provider,key}
             -> crypto.encrypt + mask; store; return masked only (full key never echoed)
```

![Control center flow](screenshots/16-control-center-flow.png)
![Admin Control Center API](screenshots/17-control-center-api.png)

## Database (new tables)
![admin_profiles table](screenshots/18-admin-profiles-table.png)
![api_keys table](screenshots/19-api-keys-table.png)

## Model — code
![models/admin_profile.py](screenshots/20-mvc-model-admin-profile-code.png)
![models/api_key.py](screenshots/21-mvc-model-api-key-code.png)
![utils/avatars.js](screenshots/30-mvc-model-avatars-util-code.png)

## Controller — code
![core/crypto.py](screenshots/22-mvc-controller-crypto-code.png)
![services/api_key_service.py](screenshots/23-mvc-controller-api-key-service-code.png)
![services/admin_user_service.py (admins excluded)](screenshots/24-mvc-controller-admin-user-service-code.png)
![routers/admin_users.py](screenshots/25-mvc-controller-admin-users-router-code.png)
![routers/admin_settings.py](screenshots/26-mvc-controller-admin-settings-router-code.png)
![adminChrome.js (no Settings; +Matching/API Keys)](screenshots/31-mvc-controller-admin-chrome-code.png)

## View — code
![pages/admin/AdminUsersPage.jsx](screenshots/27-mvc-view-admin-users-page-code.png)
![components/dashboard/ProfileDropdown.jsx](screenshots/28-mvc-view-profile-dropdown-code.png)
![components/admin/AvatarUpload.jsx](screenshots/29-mvc-view-avatar-upload-code.png)
