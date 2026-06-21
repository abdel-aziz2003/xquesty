"""
backend/check_notifications_api.py
==================================
End-to-end test for the Sprint 14 Notifications API + auto-notify hooks.
    backend\\.venv\\Scripts\\python.exe backend\\check_notifications_api.py http://127.0.0.1:8125
"""

import json
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

BASE = sys.argv[1].rstrip("/") if len(sys.argv) > 1 else "http://127.0.0.1:8125"
S = int(time.time())
REC = f"nt_rec_{S}@example.com"
CAND = f"nt_cand_{S}@example.com"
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
    print(f"Testing Notifications API at {BASE}\n")
    rec = login(REC, "recruiter"); cand = login(CAND, "candidate")
    check("logged in", all([rec, cand]))

    print("\n1. Auth guard")
    s, _ = req("GET", "/notifications")
    check("no token -> 401", s == 401, str(s))

    print("\n2. Empty initially")
    s, d = req("GET", "/notifications", token=rec)
    check("recruiter list -> 200 empty", s == 200 and d == [], str(s))

    print("\n3. Auto-notify: candidate applies -> recruiter gets a notification")
    req("POST", "/company/profile", token=rec, json_body={"company_name": "Acme Corp"})
    s, job = req("POST", "/jobs", token=rec, json_body={"title": "Backend Engineer", "status": "open"})
    job_id = job.get("id")
    s, app = req("POST", "/applications", token=cand, json_body={"job_offer_id": job_id})
    app_id = app.get("id")
    s, recn = req("GET", "/notifications", token=rec)
    check("recruiter has >=1 notification", isinstance(recn, list) and len(recn) >= 1, str(len(recn) if isinstance(recn, list) else recn))
    check("notification type=application", recn and recn[0].get("type") == "application")
    s, uc = req("GET", "/notifications/unread-count", token=rec)
    check("unread-count >= 1", uc.get("unread", 0) >= 1, str(uc.get("unread")))

    print("\n4. Auto-notify: status change -> candidate gets a notification")
    req("PUT", f"/applications/{app_id}/status", token=rec, json_body={"status": "shortlisted"})
    s, candn = req("GET", "/notifications", token=cand)
    check("candidate has a status notification", isinstance(candn, list) and any(n.get("type") == "status" for n in candn))

    print("\n5. Auto-notify: interview scheduled -> candidate notification")
    req("POST", "/interviews", token=rec, json_body={"application_id": app_id, "scheduled_at": "2026-07-01T14:00:00+00:00", "mode": "remote"})
    s, candn2 = req("GET", "/notifications", token=cand)
    check("candidate has an interview notification", isinstance(candn2, list) and any(n.get("type") == "interview" for n in candn2))

    print("\n6. Mark one read + ownership")
    nid = candn2[0]["id"]
    s, _ = req("PUT", f"/notifications/{nid}/read", token=rec)  # not recruiter's notification
    check("other user mark-read -> 403", s == 403, str(s))
    s, marked = req("PUT", f"/notifications/{nid}/read", token=cand)
    check("owner mark-read -> 200 is_read", s == 200 and marked.get("is_read") is True, str(s))

    print("\n7. Mark all read -> unread 0")
    req("PUT", "/notifications/read-all", token=cand)
    s, uc2 = req("GET", "/notifications/unread-count", token=cand)
    check("candidate unread == 0", uc2.get("unread") == 0, str(uc2.get("unread")))

    print(f"\n==== RESULT: {passed} passed, {failed} failed ====")
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
