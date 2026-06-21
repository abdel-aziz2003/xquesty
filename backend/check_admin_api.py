"""
backend/check_admin_api.py
==========================
End-to-end test for the Sprint 15 Admin Panel API.
Requires the admin to be seeded first (backend/seed_admin.py).
    backend\\.venv\\Scripts\\python.exe backend\\check_admin_api.py http://127.0.0.1:8125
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
REC = f"admin_rec_{S}@example.com"
CAND = f"admin_cand_{S}@example.com"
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
    print(f"Testing Admin API at {BASE}\n")
    admin = login(ADMIN_EMAIL, ADMIN_PW)
    rec = login(REC, PW, "recruiter")
    cand = login(CAND, PW, "candidate")
    check("admin + recruiter + candidate logged in", all([admin, rec, cand]))

    print("\n0. Admin cannot self-register (security)")
    s, _ = req("POST", "/auth/register", json_body={"email": f"x_{S}@e.com", "password": PW, "role": "admin"})
    check("register as admin -> 422", s == 422, str(s))

    print("\n1. Auth guards")
    s, _ = req("GET", "/admin/stats")
    check("no token -> 401", s == 401, str(s))
    s, _ = req("GET", "/admin/stats", token=rec)
    check("recruiter -> 403", s == 403, str(s))
    s, _ = req("GET", "/admin/stats", token=cand)
    check("candidate -> 403", s == 403, str(s))

    print("\n2. Stats")
    s, st = req("GET", "/admin/stats", token=admin)
    check("admin stats -> 200", s == 200, str(s))
    check("has admins >= 1", isinstance(st, dict) and st.get("admins", 0) >= 1, str(st.get("admins")))
    check("total_users >= 3", st.get("total_users", 0) >= 3)
    check("stat keys present", all(k in st for k in ["candidates", "recruiters", "companies", "jobs", "applications", "interviews"]))

    print("\n3. Users list + role filter (admins EXCLUDED — Sprint 17)")
    s, users = req("GET", "/admin/users", token=admin)
    check("users -> 200 list", s == 200 and isinstance(users, list) and len(users) >= 3)
    check("NO admin appears in /admin/users", all(u.get("role") != "admin" for u in users))
    s, recs = req("GET", "/admin/users?role=recruiter", token=admin)
    check("role filter works", isinstance(recs, list) and all(u.get("role") == "recruiter" for u in recs))

    print("\n4. Enable/disable a user")
    target = next((u for u in users if u.get("email") == CAND), None)
    check("found candidate in list", target is not None)
    cid = target["id"]
    s, upd = req("PUT", f"/admin/users/{cid}/status", token=admin, json_body={"is_active": False})
    check("disable -> 200 is_active false", s == 200 and upd.get("is_active") is False, str(s))
    s, upd2 = req("PUT", f"/admin/users/{cid}/status", token=admin, json_body={"is_active": True})
    check("re-enable -> is_active true", upd2.get("is_active") is True)
    # admin self-disable protection now lives on /admin/admin-users (see check_admin_cc_api.py).

    print("\n5. Jobs + companies listings")
    s, jobs = req("GET", "/admin/jobs", token=admin)
    check("admin jobs -> 200 list", s == 200 and isinstance(jobs, list))
    s, comps = req("GET", "/admin/companies", token=admin)
    check("admin companies -> 200 list", s == 200 and isinstance(comps, list))

    print(f"\n==== RESULT: {passed} passed, {failed} failed ====")
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
