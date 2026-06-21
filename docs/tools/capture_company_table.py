"""
docs/tools/capture_company_table.py
===================================
Render the LIVE `company_profiles` table structure (Sprint 5) to a PNG using the
SQLAlchemy inspector against the real database — so the screenshot reflects the
actual applied migration, reproducibly, without a manual Supabase screen-grab.

Usage (from the project root, with the backend venv + backend/.env configured):
    backend\\.venv\\Scripts\\python.exe docs\\tools\\capture_company_table.py

Output: docs/sprints/sprint-05-company-module/screenshots/01-company-table.png
"""

import sys
from pathlib import Path

TOOLS_DIR = Path(__file__).resolve().parent
DOCS_DIR = TOOLS_DIR.parent
ROOT = DOCS_DIR.parent
OUT = DOCS_DIR / "sprints" / "sprint-05-company-module" / "screenshots" / "01-company-table.png"

# Make the backend package importable and reuse the shared text renderer.
sys.path.insert(0, str(ROOT / "backend"))
sys.path.insert(0, str(TOOLS_DIR))

from capture_code_screenshots import render_text  # noqa: E402

from sqlalchemy import inspect  # noqa: E402

from app.core.database import engine  # noqa: E402


def main() -> None:
    insp = inspect(engine)
    cols = insp.get_columns("company_profiles")
    indexes = insp.get_indexes("company_profiles")
    fks = insp.get_foreign_keys("company_profiles")
    pk = insp.get_pk_constraint("company_profiles")

    rows = [
        "Table: public.company_profiles   (Supabase / PostgreSQL)",
        "-" * 72,
        f"{'column':<16}{'type':<28}{'nullable':<10}",
        "-" * 72,
    ]
    for c in cols:
        rows.append(f"{c['name']:<16}{str(c['type']):<28}{('YES' if c['nullable'] else 'NO'):<10}")
    rows.append("-" * 72)
    rows.append(f"PRIMARY KEY: {', '.join(pk.get('constrained_columns', []))}")
    for ix in indexes:
        uniq = " UNIQUE" if ix.get("unique") else ""
        rows.append(f"INDEX{uniq}: {ix['name']} ({', '.join(ix['column_names'])})")
    for fk in fks:
        rows.append(
            f"FOREIGN KEY: {', '.join(fk['constrained_columns'])} -> "
            f"{fk['referred_table']}({', '.join(fk['referred_columns'])}) "
            f"ON DELETE {fk.get('options', {}).get('ondelete', 'NO ACTION')}"
        )

    render_text("\n".join(rows), OUT, "LIVE DB  -  company_profiles table structure")
    print(f"Done -> {OUT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
