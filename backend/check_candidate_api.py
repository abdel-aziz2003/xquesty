"""
backend/check_candidate_api.py
==============================
Manual end-to-end test for the Sprint 3 Candidate Module API.

Run a backend server first (e.g. on port 8123), then:
    backend\\.venv\\Scripts\\python.exe backend\\check_candidate_api.py http://127.0.0.1:8123

It exercises, and prints PASS/FAIL for, the STEP 7 test matrix:
  1. create profile (201)
  2. update profile (200, field changes)
  3. retrieve profile (GET own + GET /{id})
  4. validation failures (missing first_name -> 422, bad phone -> 422)
  5. unauthorized access (no token -> 401, recruiter -> 403)

Uses only the standard library (urllib) so no extra deps are needed. Registers
throwaway accounts with unique emails each run.
"""

import json
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

BASE = sys.argv[1].rstrip("/") if len(sys.argv) > 1 else "http://127.0.0.1:8123"
STAMP = int(time.time())
CAND_EMAIL = f"cand_{STAMP}@example.com"
REC_EMAIL = f"rec_{STAMP}@example.com"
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
    print(f"  [{mark}] {label}{(' -> ' + extra) if extra else ''}")


def request(method, path, *, token=None, json_body=None, form=None):
    """Return (status_code, parsed_json_or_text)."""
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
    req = urllib.request.Request(url, data=data, headers=headers, method=method)
    try:
        with urllib.request.urlopen(req) as resp:
            body = resp.read().decode()
            return resp.status, (json.loads(body) if body else {})
    except urllib.error.HTTPError as e:
        body = e.read().decode()
        try:
            return e.code, json.loads(body)
        except json.JSONDecodeError:
            return e.code, body


def register_and_login(email, role):
    request("POST", "/auth/register", json_body={"email": email, "password": PASSWORD, "role": role})
    status, data = request("POST", "/auth/login", form={"username": email, "password": PASSWORD})
    assert status == 200, f"login failed for {email}: {status} {data}"
    return data["access_token"]


def main():
    print(f"Testing Candidate Module API at {BASE}\n")

    print("Setup: register + login a candidate and a recruiter")
    cand = register_and_login(CAND_EMAIL, "candidate")
    rec = register_and_login(REC_EMAIL, "recruiter")
    check("candidate + recruiter logged in", bool(cand) and bool(rec))

    print("\n5a. Unauthorized: GET /candidate/profile with NO token -> 401")
    status, _ = request("GET", "/candidate/profile")
    check("no token returns 401", status == 401, str(status))

    print("\n5b. Forbidden: recruiter on candidate-only route -> 403")
    status, _ = request("GET", "/candidate/profile", token=rec)
    check("recruiter returns 403", status == 403, str(status))

    print("\n0. Before create: GET own profile -> 404")
    status, _ = request("GET", "/candidate/profile", token=cand)
    check("missing profile returns 404", status == 404, str(status))

    print("\n4a. Validation: create with missing first_name -> 422")
    status, _ = request("POST", "/candidate/profile", token=cand,
                        json_body={"last_name": "Doe"})
    check("missing first_name returns 422", status == 422, str(status))

    print("\n4b. Validation: create with bad phone -> 422")
    status, _ = request("POST", "/candidate/profile", token=cand,
                        json_body={"first_name": "Amina", "last_name": "Doe", "phone": "abc"})
    check("bad phone returns 422", status == 422, str(status))

    print("\n1. Create profile -> 201")
    status, created = request("POST", "/candidate/profile", token=cand, json_body={
        "first_name": "Amina", "last_name": "Doe",
        "phone": "+212 600-112233", "country": "Morocco", "city": "Rabat",
        "headline": "Junior Backend Developer", "bio": "Learning FastAPI.",
    })
    check("create returns 201", status == 201, str(status))
    profile_id = created.get("id") if isinstance(created, dict) else None
    check("created profile has UUID id", bool(profile_id), str(profile_id))
    check("created first_name correct", isinstance(created, dict) and created.get("first_name") == "Amina")

    print("\n1b. Duplicate create -> 409")
    status, _ = request("POST", "/candidate/profile", token=cand,
                        json_body={"first_name": "Amina", "last_name": "Doe"})
    check("duplicate create returns 409", status == 409, str(status))

    print("\n2. Update profile (partial) -> 200, city changes")
    status, updated = request("PUT", "/candidate/profile", token=cand,
                             json_body={"city": "Casablanca", "headline": "Backend Developer"})
    check("update returns 200", status == 200, str(status))
    check("city updated", isinstance(updated, dict) and updated.get("city") == "Casablanca",
          updated.get("city") if isinstance(updated, dict) else "")
    check("headline updated", isinstance(updated, dict) and updated.get("headline") == "Backend Developer")
    check("first_name unchanged by partial update", isinstance(updated, dict) and updated.get("first_name") == "Amina")

    print("\n3a. Retrieve own profile -> 200")
    status, got = request("GET", "/candidate/profile", token=cand)
    check("GET own returns 200", status == 200, str(status))
    check("GET own matches id", isinstance(got, dict) and got.get("id") == profile_id)

    print("\n3b. Retrieve by id (recruiter, any authed user) -> 200")
    status, byid = request("GET", f"/candidate/profile/{profile_id}", token=rec)
    check("GET /{id} returns 200 for authed user", status == 200, str(status))
    check("GET /{id} matches profile", isinstance(byid, dict) and byid.get("id") == profile_id)

    print("\n3c. Retrieve unknown id -> 404")
    status, _ = request("GET", "/candidate/profile/00000000-0000-0000-0000-000000000000", token=cand)
    check("unknown id returns 404", status == 404, str(status))

    print(f"\n==== RESULT: {passed} passed, {failed} failed ====")
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
