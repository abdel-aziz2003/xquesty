"""
backend/check_interviews_api.py
===============================
End-to-end test for the Sprint 13 Interviews API.
    backend\\.venv\\Scripts\\python.exe backend\\check_interviews_api.py http://127.0.0.1:8125
"""

import json
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

BASE = sys.argv[1].rstrip("/") if len(sys.argv) > 1 else "http://127.0.0.1:8125"
S = int(time.time())
REC = f"iv_rec_{S}@example.com"
REC2 = f"iv_rec2_{S}@example.com"
CAND = f"iv_cand_{S}@example.com"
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
    print(f"Testing Interviews API at {BASE}\n")
    rec = login(REC, "recruiter"); rec2 = login(REC2, "recruiter"); cand = login(CAND, "candidate")
    check("logged in", all([rec, rec2, cand]))

    # Setup: recruiter job + candidate application
    req("POST", "/company/profile", token=rec, json_body={"company_name": "Acme Corp"})
    s, job = req("POST", "/jobs", token=rec, json_body={"title": "Backend Engineer", "status": "open"})
    job_id = job.get("id")
    s, app = req("POST", "/applications", token=cand, json_body={"job_offer_id": job_id})
    app_id = app.get("id")
    check("application created", bool(app_id))

    when = "2026-07-01T14:00:00+00:00"

    print("\n1. Auth guards")
    s, _ = req("POST", "/interviews", json_body={"application_id": app_id, "scheduled_at": when})
    check("no token -> 401", s == 401, str(s))
    s, _ = req("POST", "/interviews", token=cand, json_body={"application_id": app_id, "scheduled_at": when})
    check("candidate schedule -> 403", s == 403, str(s))
    s, _ = req("POST", "/interviews", token=rec2, json_body={"application_id": app_id, "scheduled_at": when})
    check("other recruiter schedule -> 403", s == 403, str(s))

    print("\n2. Validation")
    s, _ = req("POST", "/interviews", token=rec, json_body={"application_id": app_id, "scheduled_at": when, "mode": "telepathy"})
    check("bad mode -> 422", s == 422, str(s))

    print("\n3. Schedule interview -> 201")
    s, iv = req("POST", "/interviews", token=rec, json_body={
        "application_id": app_id, "scheduled_at": when, "mode": "remote",
        "location_or_link": "https://meet.example.com/abc", "notes": "Tech round"})
    check("schedule -> 201", s == 201, str(s))
    iv_id = iv.get("id") if isinstance(iv, dict) else None
    check("interview has id", bool(iv_id))
    check("status scheduled", iv.get("status") == "scheduled")
    check("candidate_label exposed", iv.get("candidate_label") == CAND)
    check("job_title exposed", iv.get("job_title") == "Backend Engineer")

    print("\n4. Candidate sees their interview (/me)")
    s, mine = req("GET", "/interviews/me", token=cand)
    check("candidate /me -> 200", s == 200, str(s))
    check("candidate sees it", isinstance(mine, list) and any(i.get("id") == iv_id for i in mine))

    print("\n5. Recruiter sees it (/me) + per-application")
    s, recmine = req("GET", "/interviews/me", token=rec)
    check("recruiter /me has it", isinstance(recmine, list) and any(i.get("id") == iv_id for i in recmine))
    s, forapp = req("GET", f"/interviews/application/{app_id}", token=rec)
    check("per-application -> 200", s == 200 and any(i.get("id") == iv_id for i in forapp))

    print("\n6. Update (reschedule + complete)")
    s, upd = req("PUT", f"/interviews/{iv_id}", token=rec, json_body={"status": "completed", "notes": "Went well"})
    check("update -> 200", s == 200, str(s))
    check("status completed", upd.get("status") == "completed")
    s, _ = req("PUT", f"/interviews/{iv_id}", token=rec2, json_body={"status": "cancelled"})
    check("other recruiter update -> 403", s == 403, str(s))

    print("\n7. Candidate dashboard interviews count reflects scheduled")
    # schedule a 2nd (scheduled) interview, then check candidate dashboard
    req("POST", "/interviews", token=rec, json_body={"application_id": app_id, "scheduled_at": when, "mode": "phone"})
    s, dash = req("GET", "/dashboard/candidate", token=cand)
    check("candidate dashboard interviews >= 1", isinstance(dash, dict) and dash.get("interviews", 0) >= 1, str(dash.get("interviews")))

    print(f"\n==== RESULT: {passed} passed, {failed} failed ====")
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
