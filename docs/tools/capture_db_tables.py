"""
docs/tools/capture_db_tables.py
===============================
Render LIVE database table structures to PNGs using the SQLAlchemy inspector, so
each sprint's "table" screenshot reflects the actual applied migration.

Usage (from project root, backend venv + backend/.env configured):
    backend\\.venv\\Scripts\\python.exe docs\\tools\\capture_db_tables.py

Add tables to the TABLES list as new sprints add them.
"""

import sys
from pathlib import Path

TOOLS_DIR = Path(__file__).resolve().parent
DOCS_DIR = TOOLS_DIR.parent
ROOT = DOCS_DIR.parent
SPRINTS = DOCS_DIR / "sprints"

sys.path.insert(0, str(ROOT / "backend"))
sys.path.insert(0, str(TOOLS_DIR))

from capture_code_screenshots import render_text  # noqa: E402
from sqlalchemy import inspect  # noqa: E402
from app.core.database import engine  # noqa: E402

# (table_name, sprint_slug, output_filename)
TABLES = [
    ("job_offers", "sprint-06-job-offers", "01-jobs-table.png"),
    ("applications", "sprint-07-applications", "01-applications-table.png"),
    ("cvs", "sprint-08-cv-upload", "01-cvs-table.png"),
    ("matching_scores", "sprint-09-ai-matching", "01-matching-table.png"),
    ("job_offer_links", "sprint-10-public-links", "01-links-table.png"),
    ("interviews", "sprint-13-interviews", "01-interviews-table.png"),
    ("notifications", "sprint-14-notifications", "01-notifications-table.png"),
    ("admin_profiles", "sprint-17-advanced-admin-control-center", "18-admin-profiles-table.png"),
    ("api_keys", "sprint-17-advanced-admin-control-center", "19-api-keys-table.png"),
]


def render_table(table, slug, outname):
    insp = inspect(engine)
    if not insp.has_table(table):
        print(f"  (skip, table not found) {table}")
        return
    cols = insp.get_columns(table)
    indexes = insp.get_indexes(table)
    fks = insp.get_foreign_keys(table)
    pk = insp.get_pk_constraint(table)

    rows = [
        f"Table: public.{table}   (Supabase / PostgreSQL)",
        "-" * 72,
        f"{'column':<18}{'type':<26}{'nullable':<10}",
        "-" * 72,
    ]
    for c in cols:
        rows.append(f"{c['name']:<18}{str(c['type'])[:24]:<26}{('YES' if c['nullable'] else 'NO'):<10}")
    rows.append("-" * 72)
    rows.append(f"PRIMARY KEY: {', '.join(pk.get('constrained_columns', []))}")
    for ix in indexes:
        uniq = " UNIQUE" if ix.get("unique") else ""
        rows.append(f"INDEX{uniq}: {ix['name']} ({', '.join(ix['column_names'])})")
    for fk in fks:
        rows.append(
            f"FK: {', '.join(fk['constrained_columns'])} -> "
            f"{fk['referred_table']}({', '.join(fk['referred_columns'])}) "
            f"ON DELETE {fk.get('options', {}).get('ondelete', 'NO ACTION')}"
        )
    out = SPRINTS / slug / "screenshots" / outname
    out.parent.mkdir(parents=True, exist_ok=True)
    render_text("\n".join(rows), out, f"LIVE DB  -  {table} table structure")


def main():
    for table, slug, outname in TABLES:
        render_table(table, slug, outname)
    print("Done rendering DB table screenshots.")


if __name__ == "__main__":
    main()
