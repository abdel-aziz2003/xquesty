"""
backend/check_candidate_settings_api.py
=======================================
Manual end-to-end test for the Sprint 12 Candidate Dashboard & Settings upgrade.

Run a backend server first (e.g. on port 8125), then:
    backend\\.venv\\Scripts\\python.exe backend\\check_candidate_settings_api.py http://127.0.0.1:8125

Exercises (PASS/FAIL):
  /candidate/me                 GET  (empty then populated) + PUT upsert
  /candidate/me/avatar          POST (valid PNG, oversize, bad type, fake image)
  /candidate/me/email           PUT  (wrong pw -> 401, duplicate -> 409, success)
  /candidate/me/password        PUT  (wrong pw -> 401, same -> 400, success + relogin)
  /candidate/recommended-jobs   GET  (search / skills / pagination + role guard)
  /candidate/jobs/{id}          GET  (details incl. company + match + 404)

Stdlib only (urllib). Registers throwaway accounts each run.
"""

import io
import json
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
import uuid

BASE = sys.argv[1].rstrip("/") if len(sys.argv) > 1 else "http://127.0.0.1:8125"
STAMP = int(time.time())
CAND_EMAIL = f"cand12_{STAMP}@example.com"
REC_EMAIL = f"rec12_{STAMP}@example.com"
PASSWORD = "Passw0rd!23"

passed = 0
failed = 0


def check(label, condition, extra=""):
    global passed, failed
    mark = "PASS" if condition else "FAIL"
    if condition:
        passed += 1
    else:
        failed += 1
    print(f"  [{mark}] {label}{(' -> ' + str(extra)) if extra else ''}")


def request(method, path, *, token=None, json_body=None, form=None, multipart=None):
    url = f"{BASE}{path}"
    headers = {}
    data = None
    if json_body is not None:
        data = json.dumps(json_body).encode()
        headers["Content-Type"] = "application/json"
    elif form is not None:
        data = urllib.parse.urlencode(form).encode()
        headers["Content-Type"] = "application/x-www-form-urlencoded"
    elif multipart is not None:
        boundary = "----xq" + uuid.uuid4().hex
        fname, content, ctype = multipart
        body = io.BytesIO()
        body.write(f"--{boundary}\r\n".encode())
        body.write(
            f'Content-Disposition: form-data; name="file"; filename="{fname}"\r\n'.encode()
        )
        body.write(f"Content-Type: {ctype}\r\n\r\n".encode())
        body.write(content)
        body.write(f"\r\n--{boundary}--\r\n".encode())
        data = body.getvalue()
        headers["Content-Type"] = f"multipart/form-data; boundary={boundary}"
    if token:
        headers["Authorization"] = f"Bearer {token}"
    req = urllib.request.Request(url, data=data, headers=headers, method=method)
    try:
        with urllib.request.urlopen(req) as resp:
            raw = resp.read().decode()
            return resp.status, (json.loads(raw) if raw else {})
    except urllib.error.HTTPError as e:
        raw = e.read().decode()
        try:
            return e.code, json.loads(raw)
        except json.JSONDecodeError:
            return e.code, raw


def register_and_login(email, role):
    request("POST", "/auth/register", json_body={"email": email, "password": PASSWORD, "role": role})
    status, data = request("POST", "/auth/login", form={"username": email, "password": PASSWORD})
    assert status == 200, f"login failed for {email}: {status} {data}"
    return data["access_token"]


# A 1x1 transparent PNG (valid signature + content).
PNG_1PX = bytes.fromhex(
    "89504e470d0a1a0a0000000d49484452000000010000000108060000001f15c4"
    "890000000a49444154789c6360000002000154a24f6e0000000049454e44ae426082"
)


def main():
    print(f"Testing Candidate Settings/Dashboard API at {BASE}\n")

    cand = register_and_login(CAND_EMAIL, "candidate")
    rec = register_and_login(REC_EMAIL, "recruiter")
    check("candidate + recruiter logged in", bool(cand) and bool(rec))

    print("\n1. GET /candidate/me before profile -> 200 with empty profile")
    status, me = request("GET", "/candidate/me", token=cand)
    check("me returns 200", status == 200, status)
    check("me has account email", isinstance(me, dict) and me.get("email") == CAND_EMAIL)
    check("me profile empty (no profile_id)", me.get("profile_id") is None)
    check("me avatar falls back to generic", me.get("avatar_url") == "/avatars/candidate-generic.svg", me.get("avatar_url"))

    print("\n1b. Role guard: recruiter on /candidate/me -> 403")
    status, _ = request("GET", "/candidate/me", token=rec)
    check("recruiter blocked", status == 403, status)

    print("\n2. PUT /candidate/me upsert (creates profile)")
    status, me = request("PUT", "/candidate/me", token=cand, json_body={
        "first_name": "Sara", "last_name": "Idrissi", "headline": "Frontend Dev",
        "city": "Casablanca", "gender": "female", "phone": "+212 600-111222",
    })
    check("upsert returns 200", status == 200, status)
    check("full_name composed", me.get("full_name") == "Sara Idrissi", me.get("full_name"))
    check("female fallback avatar", me.get("avatar_url") == "/avatars/candidate-female.svg", me.get("avatar_url"))

    print("\n2b. PUT /candidate/me partial update keeps other fields")
    status, me = request("PUT", "/candidate/me", token=cand, json_body={"headline": "Senior Frontend Dev"})
    check("partial update 200", status == 200, status)
    check("headline updated", me.get("headline") == "Senior Frontend Dev")
    check("first_name retained", me.get("first_name") == "Sara")

    print("\n2c. Validation: invalid gender -> 422")
    status, _ = request("PUT", "/candidate/me", token=cand, json_body={"gender": "robot"})
    check("invalid gender 422", status == 422, status)

    print("\n3. Avatar upload — valid PNG -> 200, points profile at /files/avatars")
    status, me = request("POST", "/candidate/me/avatar", token=cand,
                         multipart=("me.png", PNG_1PX, "image/png"))
    check("avatar upload 200", status == 200, status)
    check("avatar_url is uploaded path", str(me.get("avatar_url", "")).startswith("/files/avatars/"), me.get("avatar_url"))

    print("\n3b. Avatar upload — bad extension -> 400")
    status, _ = request("POST", "/candidate/me/avatar", token=cand,
                        multipart=("me.gif", PNG_1PX, "image/gif"))
    check("bad extension rejected", status == 400, status)

    print("\n3c. Avatar upload — extension OK but content not an image -> 400")
    status, _ = request("POST", "/candidate/me/avatar", token=cand,
                        multipart=("fake.png", b"not really an image", "image/png"))
    check("fake image rejected", status == 400, status)

    print("\n3d. Avatar upload — oversize (>2MB) -> 400")
    big = PNG_1PX + b"\x00" * (2 * 1024 * 1024 + 10)
    status, _ = request("POST", "/candidate/me/avatar", token=cand,
                        multipart=("big.png", big, "image/png"))
    check("oversize rejected", status == 400, status)

    print("\n4. Password change — wrong current -> 401")
    status, _ = request("PUT", "/candidate/me/password", token=cand,
                        json_body={"current_password": "nope", "new_password": "BrandNew!99"})
    check("wrong current pw 401", status == 401, status)

    print("\n4b. Password change — same as current -> 400")
    status, _ = request("PUT", "/candidate/me/password", token=cand,
                        json_body={"current_password": PASSWORD, "new_password": PASSWORD})
    check("same pw 400", status == 400, status)

    print("\n4c. Password change — success -> 204, can log in with new password")
    new_pw = "BrandNew!99"
    status, _ = request("PUT", "/candidate/me/password", token=cand,
                        json_body={"current_password": PASSWORD, "new_password": new_pw})
    check("password changed 204", status == 204, status)
    status, data = request("POST", "/auth/login", form={"username": CAND_EMAIL, "password": new_pw})
    check("login with new pw 200", status == 200, status)
    cand = data.get("access_token", cand)

    print("\n5. Email change — wrong password -> 401")
    status, _ = request("PUT", "/candidate/me/email", token=cand,
                        json_body={"new_email": f"new_{STAMP}@example.com", "current_password": "bad"})
    check("wrong pw 401", status == 401, status)

    print("\n5b. Email change — duplicate (recruiter's email) -> 409")
    status, _ = request("PUT", "/candidate/me/email", token=cand,
                        json_body={"new_email": REC_EMAIL, "current_password": new_pw})
    check("duplicate email 409", status == 409, status)

    print("\n5c. Email change — success -> 200")
    new_email = f"sara_{STAMP}@example.com"
    status, user = request("PUT", "/candidate/me/email", token=cand,
                          json_body={"new_email": new_email, "current_password": new_pw})
    check("email changed 200", status == 200, status)
    check("email is new value", isinstance(user, dict) and user.get("email") == new_email, user)

    print("\n6. Recommended jobs — recruiter posts an OPEN job, candidate searches")
    # Recruiter needs a company + an open job.
    request("POST", "/recruiter/profile", token=rec, json_body={"first_name": "Rec", "last_name": "Ruiter"})
    request("POST", "/company/profile", token=rec, json_body={"company_name": "Acme Cloud"})
    skill_tag = f"Skill{STAMP}"
    status, job = request("POST", "/jobs", token=rec, json_body={
        "title": f"Senior React Engineer {STAMP}", "description": "Build dashboards.",
        "location": "Casablanca", "employment_type": "Full-time", "experience_level": "Senior",
        "required_skills": [skill_tag, "React"], "status": "open",
    })
    check("recruiter created open job", status == 201, status)
    job_id = job.get("id") if isinstance(job, dict) else None

    status, pageblock = request("GET", "/candidate/recommended-jobs?limit=5", token=cand)
    check("recommended-jobs 200", status == 200, status)
    check("page shape has items/total/pages", all(k in pageblock for k in ("items", "total", "page", "limit", "pages")))
    found = [j for j in pageblock.get("items", []) if j.get("id") == job_id]
    check("our open job is recommended", bool(found), pageblock.get("total"))
    if found:
        j = found[0]
        check("job carries company_name", j.get("company_name") == "Acme Cloud", j.get("company_name"))
        check("job carries match_score", isinstance(j.get("match_score"), (int, float)), j.get("match_score"))

    print("\n6b. Search filter by unique title term narrows results")
    status, block2 = request("GET", f"/candidate/recommended-jobs?search={STAMP}", token=cand)
    check("search returns the job", any(x.get("id") == job_id for x in block2.get("items", [])), block2.get("total"))

    print("\n6c. Skills filter (any-match) finds the job by its unique skill")
    status, block3 = request("GET", f"/candidate/recommended-jobs?skills={skill_tag}", token=cand)
    check("skills filter returns the job", any(x.get("id") == job_id for x in block3.get("items", [])), block3.get("total"))

    print("\n6d. Skills filter with unrelated skill excludes it")
    status, block4 = request("GET", "/candidate/recommended-jobs?skills=COBOL_unlikely", token=cand)
    check("unrelated skill excludes job", all(x.get("id") != job_id for x in block4.get("items", [])), block4.get("total"))

    print("\n7. Job details -> 200 with full info")
    status, detail = request("GET", f"/candidate/jobs/{job_id}", token=cand)
    check("job details 200", status == 200, status)
    check("details has title", detail.get("title", "").startswith("Senior React Engineer"))
    check("details has company_name", detail.get("company_name") == "Acme Cloud")
    check("details has match_explanation", bool(detail.get("match_explanation")))
    check("details already_applied is False", detail.get("already_applied") is False)

    print("\n7b. Job details unknown id -> 404")
    status, _ = request("GET", "/candidate/jobs/00000000-0000-0000-0000-000000000000", token=cand)
    check("unknown job 404", status == 404, status)

    print("\n7c. Role guard: recruiter on candidate job details -> 403")
    status, _ = request("GET", f"/candidate/jobs/{job_id}", token=rec)
    check("recruiter blocked on details", status == 403, status)

    print(f"\n==== RESULT: {passed} passed, {failed} failed ====")
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
