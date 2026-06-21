"""
app/services/cv_parser.py
=========================
MVC ROLE: **CONTROLLER** (backend, helper logic). The CV text-extraction +
parsing **placeholder**. Real AI parsing arrives in Sprint 9; for now:
  - .txt files: decode the bytes as text.
  - .pdf/.docx: a clearly-labelled placeholder string (no heavy deps).
  - skills: a simple keyword scan against a small vocabulary.
  - experience: a light regex for "Role at Company" lines (best-effort).
"""

import re

# A small skill vocabulary for the placeholder keyword scan.
SKILL_VOCAB = [
    "Python", "FastAPI", "Django", "Flask", "JavaScript", "TypeScript", "React",
    "Vue", "Node.js", "PostgreSQL", "MySQL", "MongoDB", "Redis", "Docker",
    "Kubernetes", "AWS", "GCP", "Azure", "SQL", "REST", "GraphQL", "Git",
    "CI/CD", "Java", "Go", "Rust", "C++", "HTML", "CSS", "Tailwind",
]

_EXP_RE = re.compile(r"([A-Z][A-Za-z /]+?)\s+(?:at|@)\s+([A-Z][A-Za-z0-9 .&]+)")


def extract_text(content: bytes, filename: str) -> str:
    """Extract text from the uploaded bytes (placeholder for non-txt formats)."""
    lower = filename.lower()
    if lower.endswith(".txt"):
        try:
            return content.decode("utf-8", errors="replace")
        except Exception:
            return ""
    # PDF/DOCX extraction is deferred (no parsing libs yet).
    return f"[text extraction pending for {filename} — real parsing arrives in a later sprint]"


def parse_skills(text: str) -> list[str]:
    """Keyword-scan the text for known skills (case-insensitive, deduped)."""
    if not text:
        return []
    found = []
    low = text.lower()
    for skill in SKILL_VOCAB:
        if skill.lower() in low and skill not in found:
            found.append(skill)
    return found


def parse_experience(text: str) -> list[dict]:
    """Best-effort 'Role at Company' extraction (placeholder heuristic)."""
    if not text:
        return []
    out = []
    for role, company in _EXP_RE.findall(text):
        entry = {"role": role.strip(), "company": company.strip()}
        if entry not in out:
            out.append(entry)
        if len(out) >= 10:
            break
    return out
