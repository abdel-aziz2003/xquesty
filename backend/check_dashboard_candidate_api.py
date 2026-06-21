"""
backend/check_dashboard_candidate_api.py
========================================
End-to-end test for the Sprint 12 candidate dashboard stats endpoint.
    backend\\.venv\\Scripts\\python.exe backend\\check_dashboard_candidate_api.py http://127.0.0.1:8125
"""

import json
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

BASE = sys.argv[1].rstrip("/") if len(sys.argv) > 1 else "http://127.0.0.1:8125"
S = int(time.time())
REC = f"cdash_rec_{S}@example.com"
CAND = f"cdash_cand_{S}@example.com"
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


def upload_cv(token, content):
    boundary = "----xq" + str(S)
    body = (f"--{boundary}\r\n".encode()
            + b'Content-Disposition: form-data; name="file"; filename="cv.txt"\r\n'
            + b"Content-Type: text/plain\r\n\r\n" + content + b"\r\n"
            + f"--{boundary}--\r\n".encode())
    headers = {"Content-Type": f"multipart/form-data; boundary={boundary}", "Authorization": f"Bearer {token}"}
    r = urllib.request.Request(f"{BASE}/cvs/upload", data=body, headers=headers, method="POST")
    with urllib.request.urlopen(r) as resp:
        return resp.status


def login(email, role):
    req("POST", "/auth/register", json_body={"email": email, "password": PW, "role": role})
    s, d = req("POST", "/auth/login", form={"username": email, "password": PW})
    assert s == 200, f"login {email}: {s} {d}"
    return d["access_token"]


def main():
    print(f"Testing Candidate Dashboard API at {BASE}\n")
    rec = login(REC, "recruiter"); cand = login(CAND, "candidate")
    check("logged in", all([rec, cand]))

    print("\n1. Auth guards")
    s, _ = req("GET", "/dashboard/candidate")
    check("no token -> 401", s == 401, str(s))
    s, _ = req("GET", "/dashboard/candidate", token=rec)
    check("recruiter -> 403", s == 403, str(s))

    print("\n2. Empty dashboard -> zeros")
    s, d = req("GET", "/dashboard/candidate", token=cand)
    check("candidate -> 200", s == 200, str(s))
    check("zero applications", d.get("total_applications") == 0)
    check("profile_complete false", d.get("profile_complete") is False)
    check("cv_count 0", d.get("cv_count") == 0)

    print("\n3. Recruiter posts a job; candidate uploads CV + applies + profile")
    req("POST", "/company/profile", token=rec, json_body={"company_name": "Acme Corp"})
    s, job = req("POST", "/jobs", token=rec, json_body={"title": "Backend Engineer", "status": "open"})
    job_id = job.get("id")
    check("CV uploaded", upload_cv(cand, b"Python FastAPI engineer.") == 201)
    req("POST", "/candidate/profile", token=cand, json_body={"first_name": "Amelia", "last_name": "Chen"})
    s, _ = req("POST", "/applications", token=cand, json_body={"job_offer_id": job_id})
    check("applied", s == 201, str(s))

    print("\n4. Dashboard reflects live data")
    s, d = req("GET", "/dashboard/candidate", token=cand)
    check("dashboard -> 200", s == 200, str(s))
    check("total_applications == 1", d.get("total_applications") == 1, str(d.get("total_applications")))
    check("cv_count == 1", d.get("cv_count") == 1, str(d.get("cv_count")))
    check("profile_complete true", d.get("profile_complete") is True)
    recent = d.get("recent_applications", [])
    check("recent has job title", recent and recent[0].get("role") == "Backend Engineer")

    print(f"\n==== RESULT: {passed} passed, {failed} failed ====")
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
