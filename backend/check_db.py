"""
backend/check_db.py
===================
Quick connectivity check for the Supabase database. Tests BOTH connection
strings the app relies on:

  * DATABASE_URL  -> transaction pooler (port 6543) — used by the running app
  * DIRECT_URL    -> direct connection (port 5432)  — used by Alembic migrations

Run from the backend/ folder so it reads backend/.env:

    .venv\\Scripts\\python.exe check_db.py
"""

from sqlalchemy import create_engine, text

from app.core.config import settings


def check(label: str, url: str) -> bool:
    if not url:
        print(f"[SKIP] {label}: not set in .env")
        return False
    try:
        engine = create_engine(url)
        with engine.connect() as conn:
            version = conn.execute(text("SELECT version()")).scalar()
        print(f"[ OK ] {label}: {version.split(',')[0]}")
        return True
    except Exception as exc:  # noqa: BLE001 (we want to report any failure)
        msg = str(exc).splitlines()[0]
        print(f"[FAIL] {label}: {msg}")
        return False


if __name__ == "__main__":
    print("Checking Supabase connections...\n")
    app_ok = check("DATABASE_URL (pooler :6543, app)", settings.DATABASE_URL)
    mig_ok = check("DIRECT_URL  (direct :5432, alembic)", settings.DIRECT_URL)
    print()
    if app_ok and mig_ok:
        print("All good. The app and Alembic can both reach the database.")
    elif app_ok:
        print("App connection works, but the DIRECT (migration) URL failed.")
        print("On Windows the direct host is often IPv6-only. Fix: set DIRECT_URL")
        print("to the SESSION pooler (port 5432 on the ...pooler.supabase.com host).")
    else:
        print("Could not connect. Check the URLs/password in backend/.env.")
