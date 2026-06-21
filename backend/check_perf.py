"""
backend/check_perf.py
=====================
Sprint 18 — performance/pagination regression test for the admin control-center
list endpoints. Proves the N+1 fix holds: every list endpoint must answer well
under the latency budget, expose X-Total-Count, honour ?limit/?offset, and keep
search fast. Requires the admin to be seeded first (backend/seed_admin.py).

    backend\\.venv\\Scripts\\python.exe backend\\check_perf.py http://127.0.0.1:8125
"""

import json
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

BASE = sys.argv[1].rstrip("/") if len(sys.argv) > 1 else "http://127.0.0.1:8125"
ADMIN_EMAIL = "admin@xquesty.com"
ADMIN_PW = "Admin!2345"

# Per-request latency budget. Optimized endpoints answer in well under 1s; we
# allow generous head-room for a cold pool / shared CI box.
BUDGET_MS = 3000

passed = failed = 0


def check(label, cond, extra=""):
    global passed, failed
    passed, failed = (passed + 1, failed) if cond else (passed, failed + 1)
    print(f"  [{'PASS' if cond else 'FAIL'}] {label}{(' -> ' + extra) if extra else ''}")


def req(method, path, token=None, form=None):
    url, headers, data = f"{BASE}{path}", {}, None
    if form is not None:
        data = urllib.parse.urlencode(form).encode()
        headers["Content-Type"] = "application/x-www-form-urlencoded"
    if token:
        headers["Authorization"] = f"Bearer {token}"
    r = urllib.request.Request(url, data=data, headers=headers, method=method)
    t = time.time()
    try:
        with urllib.request.urlopen(r) as resp:
            body = resp.read().decode()
            return resp.status, dict(resp.headers), (json.loads(body) if body else {}), (time.time() - t) * 1000
    except urllib.error.HTTPError as e:
        return e.code, dict(e.headers), {}, (time.time() - t) * 1000


def login():
    s, _, d, _ = req("POST", "/auth/login", form={"username": ADMIN_EMAIL, "password": ADMIN_PW})
    assert s == 200, f"admin login failed: {s} {d}"
    return d["access_token"]


# (label, path) for each paginated list endpoint.
ENDPOINTS = [
    ("users", "/admin/users"),
    ("jobs", "/admin/jobs"),
    ("companies", "/admin/companies"),
    ("applications", "/admin/applications"),
    ("matching", "/admin/matching-records"),
]


def main():
    print(f"Sprint 18 performance checks at {BASE}\n")
    admin = login()
    check("admin logged in", bool(admin))

    print("\n1. Every list endpoint is fast + paginated + exposes X-Total-Count")
    for label, path in ENDPOINTS:
        s, headers, rows, ms = req("GET", f"{path}?limit=25", token=admin)
        hdr = {k.lower(): v for k, v in headers.items()}
        check(f"{label}: 200", s == 200, f"{s}")
        check(f"{label}: under {BUDGET_MS}ms", ms < BUDGET_MS, f"{ms:.0f}ms")
        check(f"{label}: X-Total-Count present", "x-total-count" in hdr, hdr.get("x-total-count", "missing"))
        check(f"{label}: page capped at limit", isinstance(rows, list) and len(rows) <= 25, f"{len(rows) if isinstance(rows, list) else '?'} rows")

    print("\n2. Pagination: offset returns a different page")
    s1, h1, p1, _ = req("GET", "/admin/users?limit=5&offset=0", token=admin)
    s2, h2, p2, _ = req("GET", "/admin/users?limit=5&offset=5", token=admin)
    ids1 = {u["id"] for u in p1}
    ids2 = {u["id"] for u in p2}
    total = int({k.lower(): v for k, v in h1.items()}.get("x-total-count", "0"))
    check("page1 and page2 disjoint", ids1.isdisjoint(ids2) or total <= 5, f"total={total}")
    check("limit=5 returns <=5 rows", len(p1) <= 5 and len(p2) <= 5)

    print("\n3. limit is clamped to the server maximum (<=200)")
    s, h, rows, _ = req("GET", "/admin/users?limit=99999", token=admin)
    check("limit over max -> 422 or clamped", s == 422 or (s == 200 and len(rows) <= 200), f"{s}")

    print("\n4. Search stays fast")
    for label, path in ENDPOINTS:
        s, _, rows, ms = req("GET", f"{path}?q=a&limit=25", token=admin)
        check(f"{label}: search 200 + fast", s == 200 and ms < BUDGET_MS, f"{s} {ms:.0f}ms")

    print(f"\n==== RESULT: {passed} passed, {failed} failed ====")
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
