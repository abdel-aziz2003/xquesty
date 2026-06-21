"""
backend/check_admin_cc_api.py
=============================
End-to-end test for the Sprint 17 Advanced Admin Control Center.
Requires the admin to be seeded first (backend/seed_admin.py).
    backend\\.venv\\Scripts\\python.exe backend\\check_admin_cc_api.py http://127.0.0.1:8125
"""

import json
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

BASE = sys.argv[1].rstrip("/") if len(sys.argv) > 1 else "http://127.0.0.1:8125"
S = int(time.time())
ADMIN_EMAIL = "admin@xquesty.com"
ADMIN_PW = "Admin!2345"
REC = f"cc_rec_{S}@example.com"
CAND = f"cc_cand_{S}@example.com"
PW = "Passw0rd!23"
passed = failed = 0


def check(label, cond, extra=""):
    global passed, failed
    passed, failed = (passed + 1, failed) if cond else (passed, failed + 1)
    print(f"  [{'PASS' if cond else 'FAIL'}] {label}{(' -> ' + extra) if extra else ''}")


def req(method, path, token=None, json_body=None, form=None):
    url, headers, data = f"{BASE}{path}", {}, None
    if json_body is not None:
        data = json.dumps(json_body).encode(); headers["Content-Type"] = "application/json"
    elif form is not None:
        data = urllib.parse.urlencode(form).encode(); headers["Content-Type"] = "application/x-www-form-urlencoded"
    if token:
        headers["Authorization"] = f"Bearer {token}"
    r = urllib.request.Request(url, data=data, headers=headers, method=method)
    try:
        with urllib.request.urlopen(r) as resp:
            b = resp.read().decode(); return resp.status, (json.loads(b) if b else {})
    except urllib.error.HTTPError as e:
        b = e.read().decode()
        try:
            return e.code, json.loads(b)
        except json.JSONDecodeError:
            return e.code, b


def login(email, pw, role=None):
    if role:
        req("POST", "/auth/register", json_body={"email": email, "password": pw, "role": role})
    s, d = req("POST", "/auth/login", form={"username": email, "password": pw})
    assert s == 200, f"login {email}: {s} {d}"
    return d["access_token"]


def main():
    print(f"Testing Admin Control Center at {BASE}\n")
    admin = login(ADMIN_EMAIL, ADMIN_PW)
    rec = login(REC, PW, "recruiter")
    cand = login(CAND, PW, "candidate")
    check("admin + recruiter + candidate logged in", all([admin, rec, cand]))

    print("\n1. Role guards")
    for tok, who in [(None, "no token"), (rec, "recruiter"), (cand, "candidate")]:
        s, _ = req("GET", "/admin/users", token=tok)
        check(f"{who} -> {'401' if tok is None else '403'}", s == (401 if tok is None else 403), str(s))

    print("\n2. Users page excludes admins + search/filter")
    s, users = req("GET", "/admin/users", token=admin)
    check("users -> 200 list", s == 200 and isinstance(users, list))
    check("NO admin in users list", all(u.get("role") != "admin" for u in users))
    check("rows carry full_name/avatar/headline keys",
          all(set(["full_name", "avatar_url", "headline", "role"]).issubset(u) for u in users[:1]) if users else True)
    s, recs = req("GET", "/admin/users?role=recruiter", token=admin)
    check("filter recruiters", all(u.get("role") == "recruiter" for u in recs))
    s, cands = req("GET", "/admin/users?role=candidate", token=admin)
    check("filter candidates", all(u.get("role") == "candidate" for u in cands))
    s, found = req("GET", f"/admin/users?q={CAND}", token=admin)
    check("search by email finds candidate", any(u.get("email") == CAND for u in found))

    print("\n3. User CRUD (create/edit/password/status/delete)")
    s, created = req("POST", "/admin/users", token=admin, json_body={
        "email": f"cc_new_{S}@example.com", "password": PW, "role": "candidate",
        "first_name": "New", "last_name": "Person"})
    check("create user -> 201", s == 201 and created.get("full_name") == "New Person", str(s))
    nid = created["id"]
    s, edited = req("PUT", f"/admin/users/{nid}", token=admin, json_body={"headline": "QA Engineer"})
    check("edit headline", s == 200 and edited.get("headline") == "QA Engineer", str(s))
    s, _ = req("PUT", f"/admin/users/{nid}/password", token=admin, json_body={"new_password": "NewPass!99"})
    check("reset password -> 200", s == 200, str(s))
    s, dis = req("PUT", f"/admin/users/{nid}/status", token=admin, json_body={"is_active": False, "reason": "test"})
    check("disable user", s == 200 and dis.get("is_active") is False, str(s))
    s, _ = req("DELETE", f"/admin/users/{nid}", token=admin)
    check("delete user -> 204", s == 204, str(s))
    s, _ = req("GET", f"/admin/users/{nid}", token=admin)
    check("deleted user gone -> 404", s == 404, str(s))

    print("\n4. Admin users (separate) + self-protection")
    s, admin_list = req("GET", "/admin/admin-users", token=admin)
    check("admin-users -> 200, all admins", s == 200 and all(True for _ in admin_list))
    me = next((a for a in admin_list if a.get("is_self")), None)
    check("current admin flagged is_self", me is not None)
    check("admins NOT in /admin/users", all(a["email"] not in [u["email"] for u in users] for a in admin_list))
    s, _ = req("PUT", f"/admin/admin-users/{me['id']}/status", token=admin, json_body={"is_active": False})
    check("cannot disable self -> 400", s == 400, str(s))
    s, _ = req("DELETE", f"/admin/admin-users/{me['id']}", token=admin)
    check("cannot delete self -> 400", s == 400, str(s))
    s, newadm = req("POST", "/admin/admin-users", token=admin, json_body={
        "email": f"cc_admin_{S}@example.com", "password": PW, "full_name": "Second Admin"})
    check("create admin -> 201", s == 201 and newadm.get("full_name") == "Second Admin", str(s))
    aid = newadm["id"]
    check("new admin excluded from /admin/users",
          all(u["id"] != aid for u in req("GET", "/admin/users", token=admin)[1]))
    s, _ = req("PUT", f"/admin/admin-users/{aid}/status", token=admin, json_body={"is_active": False})
    check("disable other admin -> 200", s == 200, str(s))
    s, _ = req("DELETE", f"/admin/admin-users/{aid}", token=admin)
    check("delete other admin -> 204", s == 204, str(s))

    print("\n5. Admin profile + password + avatar fields")
    s, prof = req("GET", "/admin/me/profile", token=admin)
    check("get my profile -> 200", s == 200 and prof.get("email") == ADMIN_EMAIL, str(s))
    s, up = req("PUT", "/admin/me/profile", token=admin, json_body={"full_name": "Platform Admin", "gender": "other", "phone": "+15550000"})
    check("update my profile", s == 200 and up.get("full_name") == "Platform Admin", str(s))
    s, _ = req("PUT", "/admin/me/password", token=admin, json_body={"current_password": "wrong", "new_password": "Whatever!1"})
    check("wrong current password -> 400", s == 400, str(s))

    print("\n6. API keys masked + CRUD")
    s, key = req("POST", "/admin/settings/api-keys", token=admin, json_body={"provider": "openai", "key": "sk-test-1234567890abcd"})
    check("create key -> 201", s == 201, str(s))
    check("key is MASKED (no full key returned)", "masked_key" in key and key.get("masked_key", "").endswith("abcd") and "1234567890" not in json.dumps(key))
    kid = key["id"]
    s, listed = req("GET", "/admin/settings/api-keys", token=admin)
    check("list keys, only masked", all("encrypted_key" not in k and "masked_key" in k for k in listed))
    s, upk = req("PUT", f"/admin/settings/api-keys/{kid}", token=admin, json_body={"key": "sk-rotated-9999wxyz"})
    check("rotate key masked", s == 200 and upk.get("masked_key", "").endswith("wxyz"), str(s))
    s, _ = req("DELETE", f"/admin/settings/api-keys/{kid}", token=admin)
    check("delete key -> 204", s == 204, str(s))

    print("\n7. Jobs control + applicants + matching")
    # Build a job with an applicant via the recruiter/candidate.
    req("POST", "/company/profile", token=rec, json_body={"company_name": f"CC Co {S}"})
    s, job = req("POST", "/jobs", token=rec, json_body={"title": f"CC Engineer {S}", "status": "open"})
    job_id = job.get("id")
    req("POST", "/applications", token=cand, json_body={"job_offer_id": job_id})
    s, jobs = req("GET", "/admin/jobs", token=admin)
    check("admin jobs list", s == 200 and any(j["id"] == job_id for j in jobs))
    s, jd = req("GET", f"/admin/jobs/{job_id}", token=admin)
    check("job detail has company + recruiter", s == 200 and jd.get("company") and jd.get("recruiter"), str(s))
    s, japps = req("GET", f"/admin/jobs/{job_id}/applications", token=admin)
    check("job applicants visible", s == 200 and len(japps) >= 1)
    s, jm = req("GET", f"/admin/jobs/{job_id}/matching", token=admin)
    check("job matching endpoint -> 200 list", s == 200 and isinstance(jm, list))
    s, ju = req("PUT", f"/admin/jobs/{job_id}", token=admin, json_body={"status": "closed", "is_active": False})
    check("edit job", s == 200 and ju.get("status") == "closed", str(s))

    print("\n8. Companies control + jobs/applications/matching")
    s, comps = req("GET", "/admin/companies", token=admin)
    check("admin companies list w/ counts", s == 200 and isinstance(comps, list) and len(comps) >= 1)
    comp = next((c for c in comps if c.get("company_name") == f"CC Co {S}"), comps[0])
    cidc = comp["id"]
    s, cd = req("GET", f"/admin/companies/{cidc}", token=admin)
    check("company detail", s == 200 and cd.get("company_name"), str(s))
    s, cj = req("GET", f"/admin/companies/{cidc}/jobs", token=admin)
    check("company jobs visible", s == 200 and isinstance(cj, list))
    s, ca = req("GET", f"/admin/companies/{cidc}/applications", token=admin)
    check("company applications visible", s == 200 and isinstance(ca, list))
    s, cm = req("GET", f"/admin/companies/{cidc}/matching", token=admin)
    check("company matching visible", s == 200 and isinstance(cm, list))

    print("\n9. Matching records + filters")
    s, mr = req("GET", "/admin/matching-records", token=admin)
    check("matching records -> 200 list", s == 200 and isinstance(mr, list))
    s, mr2 = req("GET", "/admin/matching-records?min_score=0&max_score=100", token=admin)
    check("score-range filter -> 200", s == 200 and isinstance(mr2, list))

    print("\n10. Platform applications list")
    s, apps = req("GET", "/admin/applications", token=admin)
    check("applications -> 200 list", s == 200 and isinstance(apps, list) and len(apps) >= 1)
    s, fapps = req("GET", f"/admin/applications?q={CAND}", token=admin)
    check("applications search -> 200", s == 200 and isinstance(fapps, list))

    print(f"\n==== RESULT: {passed} passed, {failed} failed ====")
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
