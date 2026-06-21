"""
backend/check_cvs_api.py
========================
End-to-end test for the Sprint 8 CV Upload & Parsing API.
    backend\\.venv\\Scripts\\python.exe backend\\check_cvs_api.py http://127.0.0.1:8125
Stdlib only; builds a multipart/form-data body by hand.
"""

import json
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

BASE = sys.argv[1].rstrip("/") if len(sys.argv) > 1 else "http://127.0.0.1:8125"
S = int(time.time())
CAND = f"cv_cand_{S}@example.com"
REC = f"cv_rec_{S}@example.com"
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


def upload(path, token, filename, content_bytes):
    boundary = "----xq" + str(S)
    body = b""
    body += f"--{boundary}\r\n".encode()
    body += f'Content-Disposition: form-data; name="file"; filename="{filename}"\r\n'.encode()
    body += b"Content-Type: application/octet-stream\r\n\r\n"
    body += content_bytes + b"\r\n"
    body += f"--{boundary}--\r\n".encode()
    headers = {"Content-Type": f"multipart/form-data; boundary={boundary}"}
    if token:
        headers["Authorization"] = f"Bearer {token}"
    r = urllib.request.Request(f"{BASE}{path}", data=body, headers=headers, method="POST")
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
    print(f"Testing CV API at {BASE}\n")
    cand = login(CAND, "candidate"); rec = login(REC, "recruiter")
    check("logged in", all([cand, rec]))

    cv_text = b"Senior Backend Engineer at Acme Corp. Skilled in Python, FastAPI, PostgreSQL, Docker and AWS."

    print("\n1. Auth guards")
    s, _ = upload("/cvs/upload", None, "cv.txt", cv_text)
    check("upload no token -> 401", s == 401, str(s))
    s, _ = upload("/cvs/upload", rec, "cv.txt", cv_text)
    check("recruiter upload (candidate-only) -> 403", s == 403, str(s))

    print("\n2. Validation")
    s, _ = upload("/cvs/upload", cand, "virus.exe", b"nope")
    check("bad extension -> 400", s == 400, str(s))
    s, _ = upload("/cvs/upload", cand, "empty.txt", b"")
    check("empty file -> 400", s == 400, str(s))

    print("\n3. Upload .txt -> 201 + parsing")
    s, cvrec = upload("/cvs/upload", cand, "amelia_cv.txt", cv_text)
    check("upload -> 201", s == 201, str(s))
    cv_id = cvrec.get("id") if isinstance(cvrec, dict) else None
    check("cv has id", bool(cv_id))
    check("file_url present", isinstance(cvrec, dict) and str(cvrec.get("file_url", "")).startswith("/files/cvs/"))
    skills = cvrec.get("parsed_skills") if isinstance(cvrec, dict) else None
    check("parsed skills found Python+FastAPI", isinstance(skills, list) and "Python" in skills and "FastAPI" in skills, str(skills))
    check("extracted_text captured", isinstance(cvrec, dict) and "Acme" in (cvrec.get("extracted_text") or ""))

    print("\n4. List own CVs")
    s, lst = req("GET", "/cvs/me", token=cand)
    check("GET /cvs/me -> 200", s == 200, str(s))
    check("list contains the CV", isinstance(lst, list) and any(c.get("id") == cv_id for c in lst))

    print("\n5. Delete")
    s, _ = req("DELETE", f"/cvs/{cv_id}", token=cand)
    check("delete -> 204", s == 204, str(s))
    s, lst2 = req("GET", "/cvs/me", token=cand)
    check("CV gone", isinstance(lst2, list) and not any(c.get("id") == cv_id for c in lst2))

    print(f"\n==== RESULT: {passed} passed, {failed} failed ====")
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
