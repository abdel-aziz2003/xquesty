"""
backend/check_dashboard_recruiter_api.py
========================================
End-to-end test for the Sprint 11 recruiter dashboard stats endpoint.
    backend\\.venv\\Scripts\\python.exe backend\\check_dashboard_recruiter_api.py http://127.0.0.1:8125
"""

import json
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

BASE = sys.argv[1].rstrip("/") if len(sys.argv) > 1 else "http://127.0.0.1:8125"
S = int(time.time())
REC = f"dashrec_{S}@example.com"
CAND = f"dashcand_{S}@example.com"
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
    print(f"Testing Recruiter Dashboard API at {BASE}\n")
    rec = login(REC, "recruiter"); cand = login(CAND, "candidate")
    check("logged in", all([rec, cand]))

    print("\n1. Auth guards")
    s, _ = req("GET", "/dashboard/recruiter")
    check("no token -> 401", s == 401, str(s))
    s, _ = req("GET", "/dashboard/recruiter", token=cand)
    check("candidate -> 403", s == 403, str(s))

    print("\n2. Empty dashboard -> zeros")
    s, d = req("GET", "/dashboard/recruiter", token=rec)
    check("recruiter -> 200", s == 200, str(s))
    check("zero jobs initially", isinstance(d, dict) and d.get("total_jobs") == 0)
    check("has_company false", d.get("has_company") is False)
    check("pipeline shape", isinstance(d.get("pipeline"), list) and len(d["pipeline"]) == 4)

    print("\n3. Create company + open job + an applicant")
    req("POST", "/company/profile", token=rec, json_body={"company_name": "Acme Corp"})
    s, job = req("POST", "/jobs", token=rec, json_body={"title": "Backend Engineer", "status": "open"})
    job_id = job.get("id")
    req("POST", "/applications", token=cand, json_body={"job_offer_id": job_id})

    print("\n4. Dashboard reflects live data")
    s, d = req("GET", "/dashboard/recruiter", token=rec)
    check("dashboard -> 200", s == 200, str(s))
    check("active_jobs == 1", d.get("active_jobs") == 1, str(d.get("active_jobs")))
    check("total_jobs == 1", d.get("total_jobs") == 1)
    check("total_applicants == 1", d.get("total_applicants") == 1, str(d.get("total_applicants")))
    check("new_applications == 1", d.get("new_applications") == 1)
    check("has_company true", d.get("has_company") is True)
    applied = next((p["count"] for p in d.get("pipeline", []) if p["stage"] == "Applied"), None)
    check("pipeline Applied == 1", applied == 1, str(applied))
    recent = d.get("recent_applications", [])
    check("recent has the application", isinstance(recent, list) and len(recent) >= 1)
    check("recent role = job title", recent and recent[0].get("role") == "Backend Engineer")
    check("recent applicant = candidate email", recent and recent[0].get("applicant") == CAND)

    print(f"\n==== RESULT: {passed} passed, {failed} failed ====")
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
