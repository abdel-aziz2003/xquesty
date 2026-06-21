"""
backend/check_company_api.py
============================
Manual end-to-end test for the Sprint 5 Company Module API.

Run a backend server first (e.g. on port 8125), then:
    backend\\.venv\\Scripts\\python.exe backend\\check_company_api.py http://127.0.0.1:8125

It exercises, and prints PASS/FAIL for:
  1. create company (201)
  2. update company (200, partial field changes)
  3. retrieve company (GET own + GET by id, incl. a candidate reading by id)
  4. validation failures (missing company_name -> 422, bad website -> 422,
     bad company_size -> 422)
  5. unauthorized access (no token -> 401, candidate on own routes -> 403)
  + duplicate create -> 409, unknown id -> 404

Uses only the standard library (urllib). Registers throwaway accounts each run.
"""

import json
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

BASE = sys.argv[1].rstrip("/") if len(sys.argv) > 1 else "http://127.0.0.1:8125"
STAMP = int(time.time())
REC_EMAIL = f"company_rec_{STAMP}@example.com"
CAND_EMAIL = f"company_cand_{STAMP}@example.com"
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
    print(f"Testing Company Module API at {BASE}\n")

    print("Setup: register + login a recruiter and a candidate")
    rec = register_and_login(REC_EMAIL, "recruiter")
    cand = register_and_login(CAND_EMAIL, "candidate")
    check("recruiter + candidate logged in", bool(rec) and bool(cand))

    print("\n5a. Unauthorized: GET /company/profile with NO token -> 401")
    status, _ = request("GET", "/company/profile")
    check("no token returns 401", status == 401, str(status))

    print("\n5b. Forbidden: candidate on recruiter-only route -> 403")
    status, _ = request("GET", "/company/profile", token=cand)
    check("candidate returns 403", status == 403, str(status))

    print("\n0. Before create: GET own company -> 404")
    status, _ = request("GET", "/company/profile", token=rec)
    check("missing company returns 404", status == 404, str(status))

    print("\n4a. Validation: create with missing company_name -> 422")
    status, _ = request("POST", "/company/profile", token=rec, json_body={"industry": "Tech"})
    check("missing company_name returns 422", status == 422, str(status))

    print("\n4b. Validation: create with bad website URL -> 422")
    status, _ = request("POST", "/company/profile", token=rec,
                        json_body={"company_name": "Acme Corp", "website": "acme.com"})
    check("bad website returns 422", status == 422, str(status))

    print("\n4c. Validation: create with bad company_size -> 422")
    status, _ = request("POST", "/company/profile", token=rec,
                        json_body={"company_name": "Acme Corp", "company_size": "many"})
    check("bad company_size returns 422", status == 422, str(status))

    print("\n1. Create company -> 201")
    status, created = request("POST", "/company/profile", token=rec, json_body={
        "company_name": "Acme Corp", "industry": "Technology · Software",
        "website": "https://acme.com", "location": "San Francisco, CA",
        "company_size": "201-500",
        "description": "Cloud-native infrastructure and AI-driven analytics.",
        "logo_url": "https://acme.com/logo.png",
        "linkedin_url": "https://linkedin.com/company/acme",
    })
    check("create returns 201", status == 201, str(status))
    company_id = created.get("id") if isinstance(created, dict) else None
    check("created company has UUID id", bool(company_id), str(company_id))
    check("created recruiter_id present", isinstance(created, dict) and bool(created.get("recruiter_id")))
    check("created company_size correct", isinstance(created, dict) and created.get("company_size") == "201-500")

    print("\n1b. Duplicate create -> 409")
    status, _ = request("POST", "/company/profile", token=rec,
                        json_body={"company_name": "Acme Two"})
    check("duplicate create returns 409", status == 409, str(status))

    print("\n2. Update company (partial) -> 200, size/location change")
    status, updated = request("PUT", "/company/profile", token=rec,
                             json_body={"company_size": "501-1000", "location": "Remote"})
    check("update returns 200", status == 200, str(status))
    check("company_size updated", isinstance(updated, dict) and updated.get("company_size") == "501-1000",
          updated.get("company_size") if isinstance(updated, dict) else "")
    check("location updated", isinstance(updated, dict) and updated.get("location") == "Remote")
    check("company_name unchanged by partial update", isinstance(updated, dict) and updated.get("company_name") == "Acme Corp")

    print("\n3a. Retrieve own company -> 200")
    status, got = request("GET", "/company/profile", token=rec)
    check("GET own returns 200", status == 200, str(status))
    check("GET own matches id", isinstance(got, dict) and got.get("id") == company_id)

    print("\n3b. Retrieve company by id (candidate can read) -> 200")
    status, by_id = request("GET", f"/company/profile/{company_id}", token=cand)
    check("GET by id returns 200 for candidate", status == 200, str(status))
    check("GET by id matches", isinstance(by_id, dict) and by_id.get("id") == company_id)

    print("\n3c. Retrieve unknown company id -> 404")
    status, _ = request("GET", "/company/profile/00000000-0000-0000-0000-000000000000", token=rec)
    check("unknown id returns 404", status == 404, str(status))

    print(f"\n==== RESULT: {passed} passed, {failed} failed ====")
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
