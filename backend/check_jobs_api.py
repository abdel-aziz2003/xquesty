"""
backend/check_jobs_api.py
=========================
Manual end-to-end test for the Sprint 6 Job Offers API.

Run a backend server first, then:
    backend\\.venv\\Scripts\\python.exe backend\\check_jobs_api.py http://127.0.0.1:8125

Covers: create (201), list (own), get by id, update (partial), delete (204),
validation (missing title 422, bad employment_type 422), authorization
(no token 401, candidate 403), "no company yet" (400), unknown id (404),
ownership (other recruiter 403/404). Stdlib only; throwaway accounts each run.
"""

import json
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

BASE = sys.argv[1].rstrip("/") if len(sys.argv) > 1 else "http://127.0.0.1:8125"
STAMP = int(time.time())
REC = f"jobs_rec_{STAMP}@example.com"
REC2 = f"jobs_rec2_{STAMP}@example.com"
CAND = f"jobs_cand_{STAMP}@example.com"
PW = "Passw0rd!23"

passed = failed = 0


def check(label, cond, extra=""):
    global passed, failed
    if cond:
        passed += 1
    else:
        failed += 1
    print(f"  [{'PASS' if cond else 'FAIL'}] {label}{(' -> ' + extra) if extra else ''}")


def req(method, path, token=None, json_body=None, form=None):
    url = f"{BASE}{path}"
    headers = {}
    data = None
    if json_body is not None:
        data = json.dumps(json_body).encode()
        headers["Content-Type"] = "application/json"
    elif form is not None:
        data = urllib.parse.urlencode(form).encode()
        headers["Content-Type"] = "application/x-www-form-urlencoded"
    if token:
        headers["Authorization"] = f"Bearer {token}"
    r = urllib.request.Request(url, data=data, headers=headers, method=method)
    try:
        with urllib.request.urlopen(r) as resp:
            body = resp.read().decode()
            return resp.status, (json.loads(body) if body else {})
    except urllib.error.HTTPError as e:
        body = e.read().decode()
        try:
            return e.code, json.loads(body)
        except json.JSONDecodeError:
            return e.code, body


def login(email, role):
    req("POST", "/auth/register", json_body={"email": email, "password": PW, "role": role})
    s, d = req("POST", "/auth/login", form={"username": email, "password": PW})
    assert s == 200, f"login failed {email}: {s} {d}"
    return d["access_token"]


def main():
    print(f"Testing Job Offers API at {BASE}\n")
    rec = login(REC, "recruiter")
    rec2 = login(REC2, "recruiter")
    cand = login(CAND, "candidate")
    check("recruiters + candidate logged in", all([rec, rec2, cand]))

    print("\n0. Auth/role guards")
    s, _ = req("GET", "/jobs")
    check("no token -> 401", s == 401, str(s))
    s, _ = req("GET", "/jobs", token=cand)
    check("candidate on /jobs -> 403", s == 403, str(s))

    print("\n1. Create job WITHOUT a company -> 400")
    s, _ = req("POST", "/jobs", token=rec, json_body={"title": "Backend Engineer"})
    check("no company -> 400", s == 400, str(s))

    print("\n2. Create the recruiter's company")
    s, _ = req("POST", "/company/profile", token=rec, json_body={"company_name": "Acme Corp"})
    check("company created", s == 201, str(s))

    print("\n3. Validation")
    s, _ = req("POST", "/jobs", token=rec, json_body={"description": "no title"})
    check("missing title -> 422", s == 422, str(s))
    s, _ = req("POST", "/jobs", token=rec, json_body={"title": "X", "employment_type": "Banana"})
    check("bad employment_type -> 422", s == 422, str(s))

    print("\n4. Create job -> 201")
    s, job = req("POST", "/jobs", token=rec, json_body={
        "title": "Senior Backend Engineer",
        "description": "Scale our backend.",
        "location": "San Francisco, CA",
        "employment_type": "Full-time",
        "experience_level": "Senior",
        "salary_min": 140000, "salary_max": 180000,
        "required_skills": ["Python", "FastAPI", "PostgreSQL"],
        "status": "open",
    })
    check("create -> 201", s == 201, str(s))
    job_id = job.get("id") if isinstance(job, dict) else None
    check("job has UUID id", bool(job_id))
    check("company_id attached", isinstance(job, dict) and bool(job.get("company_id")))
    check("required_skills round-trip", isinstance(job, dict) and job.get("required_skills") == ["Python", "FastAPI", "PostgreSQL"])

    print("\n5. List own jobs -> 200 contains the job")
    s, lst = req("GET", "/jobs", token=rec)
    check("list -> 200", s == 200, str(s))
    check("list contains created job", isinstance(lst, list) and any(j.get("id") == job_id for j in lst))

    print("\n6. Get job by id (candidate can read) -> 200")
    s, got = req("GET", f"/jobs/{job_id}", token=cand)
    check("get by id (candidate) -> 200", s == 200, str(s))

    print("\n7. Update (partial) -> 200")
    s, upd = req("PUT", f"/jobs/{job_id}", token=rec, json_body={"status": "closed", "salary_max": 200000})
    check("update -> 200", s == 200, str(s))
    check("status updated", isinstance(upd, dict) and upd.get("status") == "closed")
    check("title unchanged", isinstance(upd, dict) and upd.get("title") == "Senior Backend Engineer")

    print("\n8. Ownership: another recruiter cannot edit -> 403")
    req("POST", "/company/profile", token=rec2, json_body={"company_name": "Other Inc"})
    s, _ = req("PUT", f"/jobs/{job_id}", token=rec2, json_body={"title": "Hacked"})
    check("other recruiter update -> 403", s == 403, str(s))

    print("\n9. Unknown id -> 404")
    s, _ = req("GET", "/jobs/00000000-0000-0000-0000-000000000000", token=rec)
    check("unknown id -> 404", s == 404, str(s))

    print("\n10. Delete own job -> 204, then 404")
    s, _ = req("DELETE", f"/jobs/{job_id}", token=rec)
    check("delete -> 204", s == 204, str(s))
    s, _ = req("GET", f"/jobs/{job_id}", token=rec)
    check("deleted job now 404", s == 404, str(s))

    print(f"\n==== RESULT: {passed} passed, {failed} failed ====")
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
