"""
backend/check_public_api.py
===========================
End-to-end test for the Sprint 10 Public Job Links API.
    backend\\.venv\\Scripts\\python.exe backend\\check_public_api.py http://127.0.0.1:8125
Stdlib only; throwaway accounts each run.
"""

import json
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

BASE = sys.argv[1].rstrip("/") if len(sys.argv) > 1 else "http://127.0.0.1:8125"
S = int(time.time())
REC = f"pub_rec_{S}@example.com"
CAND = f"pub_cand_{S}@example.com"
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


def login(email, role):
    req("POST", "/auth/register", json_body={"email": email, "password": PW, "role": role})
    s, d = req("POST", "/auth/login", form={"username": email, "password": PW})
    assert s == 200, f"login {email}: {s} {d}"
    return d["access_token"]


def main():
    print(f"Testing Public Links API at {BASE}\n")
    rec = login(REC, "recruiter"); cand = login(CAND, "candidate")
    check("logged in", all([rec, cand]))

    req("POST", "/company/profile", token=rec, json_body={"company_name": "Acme Corp"})
    s, job = req("POST", "/jobs", token=rec, json_body={
        "title": "Senior Backend Engineer", "status": "open",
        "required_skills": ["Python", "FastAPI"], "location": "Remote",
    })
    job_id = job.get("id")
    check("job created", s == 201 and bool(job_id))

    print("\n1. Create public link (recruiter)")
    s, link = req("POST", f"/jobs/{job_id}/public-link", token=rec)
    check("create link -> 200", s == 200, str(s))
    slug = link.get("slug") if isinstance(link, dict) else None
    check("slug present", bool(slug))
    check("path is /public/jobs/<slug>", isinstance(link, dict) and link.get("path") == f"/public/jobs/{slug}")
    s, link2 = req("POST", f"/jobs/{job_id}/public-link", token=rec)
    check("idempotent (same slug)", isinstance(link2, dict) and link2.get("slug") == slug)

    print("\n2. Auth: candidate cannot create a link")
    s, _ = req("POST", f"/jobs/{job_id}/public-link", token=cand)
    check("candidate create link -> 403", s == 403, str(s))

    print("\n3. Public GET (no auth)")
    s, pj = req("GET", f"/public/jobs/{slug}")
    check("public job -> 200 (no token)", s == 200, str(s))
    check("title exposed", isinstance(pj, dict) and pj.get("title") == "Senior Backend Engineer")
    check("company_name exposed", isinstance(pj, dict) and pj.get("company_name") == "Acme Corp")
    check("no recruiter_id leaked", isinstance(pj, dict) and "recruiter_id" not in pj)
    s, _ = req("GET", "/public/jobs/does-not-exist")
    check("unknown slug -> 404", s == 404, str(s))

    print("\n4. Public apply (no auth)")
    s, r = req("POST", f"/public/jobs/{slug}/apply", json_body={
        "name": "Jamie Public", "email": "jamie@example.com", "cover_letter": "Hello!"})
    check("public apply -> 201", s == 201, str(s))
    check("returns ok", isinstance(r, dict) and r.get("ok") is True)
    s, _ = req("POST", f"/public/jobs/{slug}/apply", json_body={"name": "X", "email": "not-an-email"})
    check("bad email -> 422", s == 422, str(s))

    print("\n5. Public application shows up for the recruiter")
    s, applicants = req("GET", f"/applications/job/{job_id}", token=rec)
    check("recruiter applicants -> 200", s == 200, str(s))
    pub = [a for a in applicants if a.get("source") == "public"] if isinstance(applicants, list) else []
    check("public application present", len(pub) >= 1)
    check("applicant email shown", pub and pub[0].get("candidate_email") == "jamie@example.com")

    print("\n6. Regression: logged-in candidate apply still works")
    s, _ = req("POST", "/applications", token=cand, json_body={"job_offer_id": job_id})
    check("candidate platform apply -> 201", s == 201, str(s))
    s, mine = req("GET", "/applications/me", token=cand)
    check("candidate sees own application", isinstance(mine, list) and len(mine) >= 1)

    print(f"\n==== RESULT: {passed} passed, {failed} failed ====")
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
