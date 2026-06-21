"""
backend/check_upgrade_api.py
============================
End-to-end test for the Recruiter Dashboard / Job Sharing / Applicants UPGRADE
(Sprints 6, 7, 10, 11). Stdlib only; throwaway accounts each run.

Run a backend server first, then:
    backend\\.venv\\Scripts\\python.exe backend\\check_upgrade_api.py http://127.0.0.1:8125

Covers:
  Sprint 11 — recruiter /me, upsert, avatar upload, email change, password change
  Sprint 6  — auto public link on create, recruiter/me list, disable/enable/archive
  Sprint 10 — public-link regenerate (old slug dies), public apply + duplicate guard,
              disabled/archived jobs hidden from the public link
  Sprint 7  — enriched applicants list + matching score, status update,
              candidate-details-for-recruiter
  Security  — cross-recruiter isolation on jobs, applicants, candidate details
"""

import json
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

BASE = sys.argv[1].rstrip("/") if len(sys.argv) > 1 else "http://127.0.0.1:8125"
STAMP = int(time.time())
REC = f"up_rec_{STAMP}@example.com"
REC2 = f"up_rec2_{STAMP}@example.com"
CAND = f"up_cand_{STAMP}@example.com"
PW = "Passw0rd!23"

# Minimal valid 1x1 PNG (passes the server's magic-byte check).
PNG_1X1 = bytes.fromhex(
    "89504E470D0A1A0A0000000D49484452000000010000000108060000001F15C489"
    "0000000A49444154789C6360000002000154A24F710000000049454E44AE426082"
)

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


def upload(path, token, content, filename="avatar.png", ctype="image/png"):
    boundary = f"----xq{STAMP}boundary"
    body = b""
    body += f"--{boundary}\r\n".encode()
    body += (
        f'Content-Disposition: form-data; name="file"; filename="{filename}"\r\n'
    ).encode()
    body += f"Content-Type: {ctype}\r\n\r\n".encode()
    body += content + b"\r\n"
    body += f"--{boundary}--\r\n".encode()
    headers = {
        "Content-Type": f"multipart/form-data; boundary={boundary}",
        "Authorization": f"Bearer {token}",
    }
    r = urllib.request.Request(f"{BASE}{path}", data=body, headers=headers, method="POST")
    try:
        with urllib.request.urlopen(r) as resp:
            b = resp.read().decode()
            return resp.status, (json.loads(b) if b else {})
    except urllib.error.HTTPError as e:
        b = e.read().decode()
        try:
            return e.code, json.loads(b)
        except json.JSONDecodeError:
            return e.code, b


def login(email, role):
    req("POST", "/auth/register", json_body={"email": email, "password": PW, "role": role})
    s, d = req("POST", "/auth/login", form={"username": email, "password": PW})
    assert s == 200, f"login failed {email}: {s} {d}"
    return d["access_token"]


def main():
    print(f"Testing UPGRADE API at {BASE}\n")
    rec = login(REC, "recruiter")
    rec2 = login(REC2, "recruiter")
    cand = login(CAND, "candidate")
    check("recruiters + candidate logged in", all([rec, rec2, cand]))

    # ---- Sprint 11: recruiter settings -----------------------------------
    print("\n== Sprint 11: Recruiter settings ==")
    s, me = req("GET", "/recruiter/me", token=rec)
    check("GET /recruiter/me -> 200", s == 200, str(s))
    check("me has fallback avatar_url", isinstance(me, dict) and bool(me.get("avatar_url")))
    check("candidate blocked on /recruiter/me -> 403",
          req("GET", "/recruiter/me", token=cand)[0] == 403)

    s, me = req("PUT", "/recruiter/me", token=rec,
                json_body={"first_name": "Rita", "last_name": "Cruz", "position": "Lead Recruiter"})
    check("PUT /recruiter/me upsert -> 200", s == 200, str(s))
    check("full_name computed", isinstance(me, dict) and me.get("full_name") == "Rita Cruz")

    s, av = upload("/recruiter/me/avatar", rec, PNG_1X1)
    check("POST /recruiter/me/avatar -> 200", s == 200, str(s))
    check("avatar stored under /files/avatars/",
          isinstance(av, dict) and str(av.get("profile_picture_url", "")).startswith("/files/avatars/"))
    s, _ = upload("/recruiter/me/avatar", rec, b"not-an-image", filename="x.png")
    check("non-image rejected -> 400", s == 400, str(s))

    s, _ = req("PUT", "/recruiter/me/email", token=rec,
               json_body={"new_email": f"new_{REC}", "current_password": "wrong"})
    check("email change wrong password -> 401", s == 401, str(s))
    new_email = f"new_{REC}"
    s, _ = req("PUT", "/recruiter/me/email", token=rec,
               json_body={"new_email": new_email, "current_password": PW})
    check("email change -> 200", s == 200, str(s))
    s, me = req("GET", "/recruiter/me", token=rec)
    check("email reflected", isinstance(me, dict) and me.get("email") == new_email.lower())

    s, _ = req("PUT", "/recruiter/me/password", token=rec,
               json_body={"current_password": "wrong", "new_password": "BrandNew!99"})
    check("password change wrong current -> 401", s == 401, str(s))
    s, _ = req("PUT", "/recruiter/me/password", token=rec,
               json_body={"current_password": PW, "new_password": PW})
    check("password same as current -> 400", s == 400, str(s))
    s, _ = req("PUT", "/recruiter/me/password", token=rec,
               json_body={"current_password": PW, "new_password": "BrandNew!99"})
    check("password change -> 204", s == 204, str(s))
    s, _ = req("POST", "/auth/login", form={"username": new_email, "password": "BrandNew!99"})
    check("login with new email+password -> 200", s == 200, str(s))

    # ---- Sprint 6: jobs + auto link --------------------------------------
    print("\n== Sprint 6: Job offers ==")
    req("POST", "/company/profile", token=rec, json_body={"company_name": "Acme Corp"})
    req("POST", "/company/profile", token=rec2, json_body={"company_name": "Other Inc"})
    s, job = req("POST", "/jobs", token=rec, json_body={
        "title": "Senior Backend Engineer",
        "description": "Scale our backend.",
        "location": "Lisbon",
        "employment_type": "Full-time",
        "experience_level": "Senior",
        "required_skills": ["Python", "FastAPI", "PostgreSQL"],
        "status": "open",
    })
    check("create job -> 201", s == 201, str(s))
    job_id = job.get("id") if isinstance(job, dict) else None
    check("auto public_slug on create", isinstance(job, dict) and bool(job.get("public_slug")))
    check("is_active true", isinstance(job, dict) and job.get("is_active") is True)
    check("applicants_count 0", isinstance(job, dict) and job.get("applicants_count") == 0)
    auto_slug = job.get("public_slug")

    s, lst = req("GET", "/jobs/recruiter/me", token=rec)
    check("GET /jobs/recruiter/me -> 200", s == 200, str(s))
    check("list contains job", isinstance(lst, list) and any(j.get("id") == job_id for j in lst))

    # ---- Sprint 10: public link regenerate -------------------------------
    print("\n== Sprint 10: Public link ==")
    s, link = req("POST", f"/jobs/{job_id}/public-link", token=rec)
    check("POST public-link -> 200", s == 200, str(s))
    check("link slug == auto slug", isinstance(link, dict) and link.get("slug") == auto_slug)
    s, got = req("GET", f"/public/jobs/{auto_slug}")
    check("public job by slug (no auth) -> 200", s == 200, str(s))

    s, regen = req("PUT", f"/jobs/{job_id}/public-link/regenerate", token=rec)
    check("regenerate -> 200", s == 200, str(s))
    new_slug = regen.get("slug") if isinstance(regen, dict) else None
    check("new slug differs", bool(new_slug) and new_slug != auto_slug)
    check("regenerated_at set", isinstance(regen, dict) and bool(regen.get("regenerated_at")))
    check("old slug now 404", req("GET", f"/public/jobs/{auto_slug}")[0] == 404)
    check("new slug 200", req("GET", f"/public/jobs/{new_slug}")[0] == 200)
    check("rec2 cannot regenerate -> 403",
          req("PUT", f"/jobs/{job_id}/public-link/regenerate", token=rec2)[0] == 403)

    # ---- Sprint 7: applications + matching + applicants -------------------
    print("\n== Sprint 7: Applications ==")
    s, app = req("POST", "/applications", token=cand, json_body={"job_offer_id": job_id})
    check("candidate apply -> 201", s == 201, str(s))
    app_id = app.get("id") if isinstance(app, dict) else None
    check("duplicate apply -> 409",
          req("POST", "/applications", token=cand, json_body={"job_offer_id": job_id})[0] == 409)
    check("recruiter cannot apply -> 403",
          req("POST", "/applications", token=rec, json_body={"job_offer_id": job_id})[0] == 403)

    s, _ = req("POST", f"/matching/recalculate/job/{job_id}", token=rec)
    check("recalc matching -> 200", s == 200, str(s))

    s, applicants = req("GET", f"/jobs/{job_id}/applications", token=rec)
    check("GET /jobs/{id}/applications -> 200", s == 200, str(s))
    check("applicants list has candidate", isinstance(applicants, list) and len(applicants) >= 1)
    if isinstance(applicants, list) and applicants:
        a0 = applicants[0]
        check("applicant has match_score", "match_score" in a0 and a0["match_score"] is not None)
        check("applicant has email", bool(a0.get("email")))
    check("rec2 cannot see applicants -> 403",
          req("GET", f"/jobs/{job_id}/applications", token=rec2)[0] == 403)

    s, m = req("GET", f"/jobs/{job_id}/matching", token=rec)
    check("GET /jobs/{id}/matching -> 200", s == 200, str(s))
    check("matching has rows", isinstance(m, list) and len(m) >= 1)

    s, upd = req("PUT", f"/applications/{app_id}/status", token=rec,
                 json_body={"status": "shortlisted"})
    check("update status -> 200", s == 200, str(s))
    check("status shortlisted", isinstance(upd, dict) and upd.get("status") == "shortlisted")

    # candidate id from applicants
    cand_id = None
    if isinstance(applicants, list) and applicants:
        cand_id = applicants[0].get("candidate_id")
    print("\n== Sprint 7: Candidate details for recruiter ==")
    s, det = req("GET", f"/recruiter/candidates/{cand_id}", token=rec)
    check("recruiter candidate details -> 200", s == 200, str(s))
    check("details list the application",
          isinstance(det, dict) and any(x.get("job_id") == job_id for x in det.get("applications", [])))
    check("rec2 candidate details (not their applicant) -> 403",
          req("GET", f"/recruiter/candidates/{cand_id}", token=rec2)[0] == 403)

    # ---- Sprint 10: public apply + duplicate guard -----------------------
    print("\n== Sprint 10: Public apply ==")
    pub_email = f"walkin_{STAMP}@example.com"
    s, _ = req("POST", f"/public/jobs/{new_slug}/apply", json_body={
        "name": "Walk In", "email": pub_email, "cover_letter": "Hi"})
    check("public apply -> 201", s == 201, str(s))
    s, _ = req("POST", f"/public/jobs/{new_slug}/apply", json_body={
        "name": "Walk In", "email": pub_email})
    check("public duplicate apply -> 409", s == 409, str(s))

    # ---- Sprint 6: disable / enable / archive ----------------------------
    print("\n== Sprint 6: Disable / archive ==")
    check("rec2 cannot disable -> 403",
          req("PUT", f"/jobs/{job_id}/disable", token=rec2)[0] == 403)
    s, d = req("PUT", f"/jobs/{job_id}/disable", token=rec)
    check("disable -> 200", s == 200, str(s))
    check("is_active false", isinstance(d, dict) and d.get("is_active") is False)
    check("disabled job hidden from public -> 404", req("GET", f"/public/jobs/{new_slug}")[0] == 404)
    check("apply to disabled -> 404",
          req("POST", f"/public/jobs/{new_slug}/apply",
              json_body={"name": "X", "email": f"x_{STAMP}@e.com"})[0] == 404)
    s, e = req("PUT", f"/jobs/{job_id}/enable", token=rec)
    check("enable -> 200", s == 200 and isinstance(e, dict) and e.get("is_active") is True, str(s))
    check("re-enabled public -> 200", req("GET", f"/public/jobs/{new_slug}")[0] == 200)
    s, ar = req("PUT", f"/jobs/{job_id}/archive", token=rec)
    check("archive -> 200", s == 200, str(s))
    check("status archived", isinstance(ar, dict) and ar.get("status") == "archived")
    check("archived job hidden from public -> 404", req("GET", f"/public/jobs/{new_slug}")[0] == 404)

    print(f"\n==== RESULT: {passed} passed, {failed} failed ====")
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
