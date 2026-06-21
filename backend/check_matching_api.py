"""
backend/check_matching_api.py
=============================
End-to-end test for the Sprint 9 AI Matching API (rule-based).
    backend\\.venv\\Scripts\\python.exe backend\\check_matching_api.py http://127.0.0.1:8125
Stdlib only. Exercises the full chain: company -> job -> CV -> apply -> recalc.
"""

import json
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

BASE = sys.argv[1].rstrip("/") if len(sys.argv) > 1 else "http://127.0.0.1:8125"
S = int(time.time())
REC = f"match_rec_{S}@example.com"
CAND = f"match_cand_{S}@example.com"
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


def upload(token, filename, content):
    boundary = "----xq" + str(S)
    body = (f"--{boundary}\r\n".encode()
            + f'Content-Disposition: form-data; name="file"; filename="{filename}"\r\n'.encode()
            + b"Content-Type: text/plain\r\n\r\n" + content + b"\r\n"
            + f"--{boundary}--\r\n".encode())
    headers = {"Content-Type": f"multipart/form-data; boundary={boundary}", "Authorization": f"Bearer {token}"}
    r = urllib.request.Request(f"{BASE}/cvs/upload", data=body, headers=headers, method="POST")
    with urllib.request.urlopen(r) as resp:
        return resp.status, json.loads(resp.read().decode())


def login(email, role):
    req("POST", "/auth/register", json_body={"email": email, "password": PW, "role": role})
    s, d = req("POST", "/auth/login", form={"username": email, "password": PW})
    assert s == 200, f"login {email}: {s} {d}"
    return d["access_token"]


def main():
    print(f"Testing Matching API at {BASE}\n")
    rec = login(REC, "recruiter"); cand = login(CAND, "candidate")
    check("logged in", all([rec, cand]))

    # Setup: company + job with required skills
    req("POST", "/company/profile", token=rec, json_body={"company_name": "Acme Corp"})
    s, job = req("POST", "/jobs", token=rec, json_body={
        "title": "Senior Backend Engineer", "status": "open",
        "required_skills": ["Python", "FastAPI", "PostgreSQL", "Docker"],
    })
    job_id = job.get("id")
    check("job created with skills", s == 201 and bool(job_id))

    # Candidate uploads a matching CV, then applies
    cv_text = b"Senior Backend Engineer at Acme Corp. Experienced in Python, FastAPI, PostgreSQL, Docker and AWS."
    su, _ = upload(cand, "cv.txt", cv_text)
    check("CV uploaded", su == 201, str(su))
    sa, _ = req("POST", "/applications", token=cand, json_body={"job_offer_id": job_id})
    check("candidate applied", sa == 201, str(sa))

    print("\n1. Auth guards")
    s, _ = req("POST", f"/matching/recalculate/job/{job_id}", token=cand)
    check("candidate recalc -> 403", s == 403, str(s))
    s, _ = req("POST", "/matching/recalculate/job/00000000-0000-0000-0000-000000000000", token=rec)
    check("recalc unknown job -> 404", s == 404, str(s))

    print("\n2. Recalculate (recruiter)")
    s, scores = req("POST", f"/matching/recalculate/job/{job_id}", token=rec)
    check("recalc -> 200", s == 200, str(s))
    check("returns >=1 score", isinstance(scores, list) and len(scores) >= 1)
    top = scores[0] if scores else {}
    check("skills_score == 100 (4/4 matched)", top.get("skills_score") == 100.0, str(top.get("skills_score")))
    check("overall score > 0", (top.get("score") or 0) > 0, str(top.get("score")))
    check("candidate_email exposed", top.get("candidate_email") == CAND)
    check("explanation present", bool(top.get("explanation")))

    print("\n3. Recruiter reads scores")
    s, jscores = req("GET", f"/matching/job/{job_id}", token=rec)
    check("GET /matching/job -> 200", s == 200, str(s))
    check("non-empty", isinstance(jscores, list) and len(jscores) >= 1)

    print("\n4. Candidate recommendations")
    s, mine = req("GET", "/matching/candidate/me", token=cand)
    check("GET /matching/candidate/me -> 200", s == 200, str(s))
    check("contains the job (nested)", isinstance(mine, list) and any(
        (m.get("job") or {}).get("id") == job_id for m in mine))

    print(f"\n==== RESULT: {passed} passed, {failed} failed ====")
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
