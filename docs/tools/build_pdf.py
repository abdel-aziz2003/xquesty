"""
docs/tools/build_pdf.py
=======================
Regenerate a sprint's course-style PDF from its Markdown files.

Usage (from the project root, with a Python that has the deps installed):

    python docs/tools/build_pdf.py 0   # -> sprint-00-architecture/sprint-00-architecture.pdf
    python docs/tools/build_pdf.py 1   # -> sprint-01-landing-page/sprint-01-landing-page.pdf
    python docs/tools/build_pdf.py 2   # -> sprint-02-authentication/sprint-02-authentication.pdf
    python docs/tools/build_pdf.py all # rebuilds every known sprint

Dependencies:
    pip install xhtml2pdf markdown

How it works
------------
1. Resolves the sprint's *descriptive* folder name (e.g. sprint-02-authentication)
   from the SPRINTS registry below.
2. Reads the SPRINT_*.md files of the requested sprint plus MVC_MAPPING.md, in a
   fixed reading order.
3. Converts Markdown -> HTML (tables, fenced code blocks, headings).
4. For every screenshot reference:
       - if the image file exists  -> embed it
       - if it is missing          -> draw a "[SCREENSHOT PENDING]" box
5. Sanitizes characters the default PDF fonts cannot draw (box-drawing glyphs
   used in folder trees, emoji, smart quotes) into safe ASCII equivalents.
6. Wraps everything in a simple stylesheet and writes the PDF with xhtml2pdf.

Each sprint folder is descriptively named and each PDF carries a descriptive
title (never just "Sprint 0"). The MVC_MAPPING.md chapter is included so the
PDF documents the Model-View-Controller breakdown for that sprint.
"""

import re
import sys
from pathlib import Path

import markdown
from xhtml2pdf import pisa

# --- Paths --------------------------------------------------------------
TOOLS_DIR = Path(__file__).resolve().parent          # docs/tools
DOCS_DIR = TOOLS_DIR.parent                          # docs
SPRINTS_DIR = DOCS_DIR / "sprints"

# Sprint registry: number -> (descriptive folder/slug, human-readable title).
# The folder on disk, the output PDF name, and the PDF cover title all derive
# from this single source of truth.
SPRINTS = {
    0: ("sprint-00-architecture", "Architecture & Project Setup"),
    1: ("sprint-01-landing-page", "Landing Page"),
    2: ("sprint-02-authentication", "Authentication"),
    3: ("sprint-03-candidate-module", "Candidate Module"),
    4: ("sprint-04-recruiter-module", "Recruiter Module"),
    5: ("sprint-05-company-module", "Company Module"),
    6: ("sprint-06-job-offers", "Job Offers"),
    7: ("sprint-07-applications", "Applications"),
    8: ("sprint-08-cv-upload", "CV Upload & Parsing"),
    9: ("sprint-09-ai-matching", "AI Matching Engine"),
    10: ("sprint-10-public-links", "Public Job Links"),
    11: ("sprint-11-recruiter-dashboard", "Recruiter Dashboard"),
    12: ("sprint-12-candidate-dashboard", "Candidate Dashboard"),
    13: ("sprint-13-interviews", "Interview Management"),
    14: ("sprint-14-notifications", "Notifications"),
    15: ("sprint-15-admin", "Admin Panel"),
    16: ("sprint-16-final", "Testing, Optimization & Deployment"),
    17: ("sprint-17-advanced-admin-control-center", "Advanced Admin Control Center"),
    18: ("sprint-18-performance-optimization", "Performance Optimization"),
}

# The Markdown files that make up a sprint PDF, in reading order. Missing files
# are skipped gracefully, so a sprint only needs the docs it actually has.
#   * MVC_MAPPING.md  -> the Model-View-Controller chapter (every sprint).
#   * STITCH_DESIGN.md -> the "Stitch MCP Design" chapter (frontend sprints):
#     prompt, generated layouts, component hierarchy, responsive strategy,
#     screenshots, design decisions, and how React maps to the Stitch design.
DOC_ORDER = [
    "SPRINT_ARCHITECTURE.md",
    "SPRINT_FOLDER_STRUCTURE.md",
    "SPRINT_IMPLEMENTATION_PLAN.md",
    "STITCH_DESIGN.md",
    "MVC_MAPPING.md",
    "SPRINT_REPORT.md",
]

# --- Character sanitization --------------------------------------------
# xhtml2pdf's built-in fonts (Helvetica) cannot render box-drawing or emoji.
# We map the characters we actually use to ASCII so the PDF stays readable.
CHAR_MAP = {
    "│": "|", "─": "-", "├": "+", "└": "+", "┌": "+", "┐": "+",
    "┘": "+", "┬": "+", "┴": "+", "┼": "+", "►": ">", "▼": "v",
    "✅": "[OK]", "❌": "[X]", "⚠": "[!]", "✓": "[x]",
    "→": "->", "←": "<-", "↔": "<->", "•": "-", "·": "-",
    "“": '"', "”": '"', "‘": "'", "’": "'", "–": "-", "—": "--",
    "…": "...", "≈": "~", "×": "x",
}


def sanitize(text: str) -> str:
    """Replace known unrenderable glyphs, then drop any leftover non-Latin-1."""
    for bad, good in CHAR_MAP.items():
        text = text.replace(bad, good)
    # Anything still outside Latin-1 would render as a blank box -> replace.
    return text.encode("latin-1", "replace").decode("latin-1")


# --- Image handling -----------------------------------------------------
IMG_MD = re.compile(r"!\[([^\]]*)\]\((screenshots/[^)\s]+)\)")


def process_images(md_text: str, sprint_dir: Path) -> str:
    """Swap missing screenshots for placeholder boxes; keep existing ones."""

    def repl(match: "re.Match") -> str:
        alt, rel = match.group(1), match.group(2)
        if (sprint_dir / rel).exists():
            # Embed the real screenshot inside a figure with a caption.
            return (
                f'\n\n<div class="shot">'
                f'<img src="{rel}" alt="{alt}" />'
                f'<div class="caption">{alt}</div>'
                f"</div>\n\n"
            )
        # Missing -> draw the placeholder box so the gap is visible.
        return (
            f'\n\n<div class="pending">[SCREENSHOT PENDING]<br/>{rel}</div>\n\n'
        )

    return IMG_MD.sub(repl, md_text)


def link_callback(uri: str, rel: str, sprint_dir: Path) -> str:
    """Tell xhtml2pdf where 'screenshots/xx.png' lives on disk."""
    candidate = (sprint_dir / uri).resolve()
    return str(candidate) if candidate.exists() else uri


# --- HTML assembly ------------------------------------------------------
CSS = """
@page { size: A4; margin: 2cm; }
body { font-family: Helvetica, Arial, sans-serif; font-size: 10pt; color: #1f2937; line-height: 1.45; }
h1 { color: #6d28d9; font-size: 20pt; border-bottom: 2px solid #6d28d9; padding-bottom: 4px; }
h2 { color: #5b21b6; font-size: 15pt; margin-top: 18px; }
h3 { color: #374151; font-size: 12pt; }
code { font-family: Courier, monospace; background: #f3f4f6; font-size: 9pt; }
pre { font-family: Courier, monospace; background: #f6f5fb; border: 1px solid #e5e4e7;
      padding: 8px; font-size: 8.5pt; }
table { border-collapse: collapse; width: 100%; margin: 8px 0; }
th, td { border: 1px solid #d1d5db; padding: 4px 6px; font-size: 9pt; text-align: left; }
th { background: #ede9fe; }
img { max-width: 100%; border: 1px solid #d1d5db; margin: 6px 0; }
.pending { border: 2px dashed #9ca3af; background: #f9fafb; color: #6b7280;
           padding: 18px; text-align: center; font-family: Courier, monospace; font-size: 9pt; }
.shot { margin: 10px 0; }
.caption { font-size: 8.5pt; color: #6b7280; font-style: italic; margin-top: 2px; }
.cover { text-align: center; margin-top: 200px; }
.cover h1 { border: none; font-size: 32pt; }
.cover .sub { font-size: 16pt; color: #6b7280; }
.divider { page-break-before: always; }
"""


def build_cover(sprint_num: int, title: str) -> str:
    return f"""
    <div class="cover">
      <h1>XQuesty</h1>
      <p class="sub">Sprint {sprint_num:02d} &mdash; {title}</p>
      <p class="sub">Course-style build &amp; learning document</p>
    </div>
    """


def build_pdf(sprint_num: int) -> Path:
    if sprint_num not in SPRINTS:
        known = ", ".join(str(k) for k in sorted(SPRINTS))
        raise SystemExit(f"Unknown sprint {sprint_num}. Known sprints: {known}")
    slug, title = SPRINTS[sprint_num]
    sprint_dir = SPRINTS_DIR / slug
    if not sprint_dir.is_dir():
        raise SystemExit(f"Sprint folder not found: {sprint_dir}")

    md = markdown.Markdown(extensions=["tables", "fenced_code", "sane_lists"])

    parts = [build_cover(sprint_num, title)]
    for name in DOC_ORDER:
        path = sprint_dir / name
        if not path.exists():
            print(f"  (skip, not found) {name}")
            continue
        raw = path.read_text(encoding="utf-8")
        raw = process_images(raw, sprint_dir)
        md.reset()
        html_body = md.convert(raw)
        parts.append(f'<div class="divider">{html_body}</div>')

    full_html = (
        f"<html><head><meta charset='utf-8'><style>{CSS}</style></head>"
        f"<body>{''.join(parts)}</body></html>"
    )
    full_html = sanitize(full_html)

    out_path = sprint_dir / f"{slug}.pdf"
    with out_path.open("wb") as fh:
        result = pisa.CreatePDF(
            full_html,
            dest=fh,
            link_callback=lambda uri, rel: link_callback(uri, rel, sprint_dir),
        )
    if result.err:
        raise SystemExit(f"PDF generation failed with {result.err} error(s).")
    return out_path


def main() -> None:
    if len(sys.argv) < 2:
        raise SystemExit(
            "Usage: python docs/tools/build_pdf.py <sprint-number|all>"
        )

    arg = sys.argv[1].strip().lower()
    if arg == "all":
        targets = sorted(SPRINTS)
    else:
        try:
            targets = [int(arg)]
        except ValueError:
            raise SystemExit("Sprint number must be an integer (e.g. 0) or 'all'.")

    for sprint_num in targets:
        print(f"Building PDF for sprint {sprint_num:02d} ...")
        out = build_pdf(sprint_num)
        print(f"Done -> {out}")


if __name__ == "__main__":
    main()
