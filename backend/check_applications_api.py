"""
backend/check_applications_api.py
=================================
End-to-end test for the Sprint 7 Applications API.
    backend\\.venv\\Scripts\\python.exe backend\\check_applications_api.py http://127.0.0.1:8125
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
REC = f"app_rec_{S}@example.com"
REC2 = f"app_rec2_{S}@example.com"
CAND = f"app_cand_{S}@example.com"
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
    print(f"Testing Applications API at {BASE}\n")
    rec = login(REC, "recruiter"); rec2 = login(REC2, "recruiter"); cand = login(CAND, "candidate")
    check("logged in", all([rec, rec2, cand]))

    # recruiter sets up company + open job
    req("POST", "/company/profile", token=rec, json_body={"company_name": "Acme Corp"})
    s, job = req("POST", "/jobs", token=rec, json_body={"title": "Backend Engineer", "status": "open"})
    job_id = job.get("id")
    check("job created", s == 201 and bool(job_id))

    print("\n1. Auth guards")
    s, _ = req("POST", "/applications", json_body={"job_offer_id": job_id})
    check("apply no token -> 401", s == 401, str(s))
    s, _ = req("POST", "/applications", token=rec, json_body={"job_offer_id": job_id})
    check("recruiter apply (candidate-only) -> 403", s == 403, str(s))

    print("\n2. Apply")
    s, app = req("POST", "/applications", token=cand, json_body={"job_offer_id": job_id, "cover_letter": "Hi!"})
    check("apply -> 201", s == 201, str(s))
    app_id = app.get("id") if isinstance(app, dict) else None
    check("application has id", bool(app_id))
    check("nested job present", isinstance(app, dict) and isinstance(app.get("job"), dict) and app["job"].get("title") == "Backend Engineer")
    s, _ = req("POST", "/applications", token=cand, json_body={"job_offer_id": job_id})
    check("duplicate apply -> 409", s == 409, str(s))
    s, _ = req("POST", "/applications", token=cand, json_body={"job_offer_id": "00000000-0000-0000-0000-000000000000"})
    check("apply unknown job -> 404", s == 404, str(s))

    print("\n3. Candidate lists own applications")
    s, mine = req("GET", "/applications/me", token=cand)
    check("GET /me -> 200", s == 200, str(s))
    check("contains the application", isinstance(mine, list) and any(a.get("id") == app_id for a in mine))

    print("\n4. Recruiter views applicants")
    s, applicants = req("GET", f"/applications/job/{job_id}", token=rec)
    check("recruiter applicants -> 200", s == 200, str(s))
    check("applicant email exposed", isinstance(applicants, list) and applicants and applicants[0].get("candidate_email") == CAND)
    s, _ = req("GET", f"/applications/job/{job_id}", token=rec2)
    check("other recruiter applicants -> 403", s == 403, str(s))

    print("\n5. Status update")
    s, upd = req("PUT", f"/applications/{app_id}/status", token=rec, json_body={"status": "shortlisted"})
    check("update status -> 200", s == 200, str(s))
    check("status = shortlisted", isinstance(upd, dict) and upd.get("status") == "shortlisted")
    s, _ = req("PUT", f"/applications/{app_id}/status", token=rec, json_body={"status": "banana"})
    check("bad status -> 422", s == 422, str(s))
    s, _ = req("PUT", f"/applications/{app_id}/status", token=rec2, json_body={"status": "rejected"})
    check("other recruiter status -> 403", s == 403, str(s))

    print("\n6. Withdraw")
    s, _ = req("DELETE", f"/applications/{app_id}", token=cand)
    check("withdraw -> 204", s == 204, str(s))
    s, mine2 = req("GET", "/applications/me", token=cand)
    check("application gone", isinstance(mine2, list) and not any(a.get("id") == app_id for a in mine2))

    print(f"\n==== RESULT: {passed} passed, {failed} failed ====")
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
