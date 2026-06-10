# pdf_parser.py
# ─────────────────────────────────────────────────────────────────────────────
# Responsible ONLY for reading a PDF and returning clean plain text.
# Uses pdfplumber as the primary engine (handles tables & columns well),
# with PyPDF2 as a fallback.
# ─────────────────────────────────────────────────────────────────────────────

import io
import re

try:
    import pdfplumber
    PDFPLUMBER_AVAILABLE = True
except ImportError:
    PDFPLUMBER_AVAILABLE = False

try:
    import PyPDF2
    PYPDF2_AVAILABLE = True
except ImportError:
    PYPDF2_AVAILABLE = False


def extract_text_from_pdf(uploaded_file) -> str:
    """
    Extract plain text from a Streamlit UploadedFile (or any file-like object).

    Strategy
    --------
    1. Try pdfplumber – best at multi-column / tabular layouts.
    2. Fall back to PyPDF2 if pdfplumber is unavailable.
    3. Return empty string (never raise) so the caller can handle gracefully.
    """
    raw_bytes = uploaded_file.read()

    # ── pdfplumber path ───────────────────────────────────────────────────────
    if PDFPLUMBER_AVAILABLE:
        try:
            with pdfplumber.open(io.BytesIO(raw_bytes)) as pdf:
                pages = [page.extract_text() or "" for page in pdf.pages]
            text = "\n".join(pages)
            if text.strip():
                return _clean_text(text)
        except Exception:
            pass  # fall through to PyPDF2

    # ── PyPDF2 fallback ───────────────────────────────────────────────────────
    if PYPDF2_AVAILABLE:
        try:
            reader = PyPDF2.PdfReader(io.BytesIO(raw_bytes))
            pages = [page.extract_text() or "" for page in reader.pages]
            text = "\n".join(pages)
            if text.strip():
                return _clean_text(text)
        except Exception:
            pass

    return ""  # both engines failed – caller will show an error


def _clean_text(text: str) -> str:
    """
    Normalise whitespace, remove null bytes, and collapse blank lines.
    Keeps the text human-readable for display and reliable for NLP.
    """
    text = text.replace("\x00", "")                  # null bytes
    text = re.sub(r"\r\n|\r", "\n", text)            # unify line endings
    text = re.sub(r"[ \t]+", " ", text)              # collapse spaces/tabs
    text = re.sub(r"\n{3,}", "\n\n", text)           # max 2 consecutive newlines
    return text.strip()


def detect_resume_sections(text: str) -> dict:
    """
    Detect common résumé sections using simple keyword matching (case-insensitive).

    Returns a dict  {section_name: bool}  where True = section found.
    """
    section_keywords = {
        "Education":       ["education", "academic", "degree", "university",
                            "college", "school", "b.tech", "b.sc", "m.sc", "m.tech", "bachelor", "master"],
        "Skills":          ["skills", "technical skills", "core competencies",
                            "technologies", "proficiencies"],
        "Experience":      ["experience", "work experience", "employment",
                            "internship", "intern", "job", "position", "roles"],
        "Projects":        ["projects", "personal projects", "academic projects",
                            "portfolio", "open source"],
        "Certifications":  ["certification", "certifications", "certificate",
                            "certified", "credential", "license"],
        "Achievements":    ["achievement", "achievements", "awards", "honours",
                            "honors", "recognition", "accomplishment"],
    }

    text_lower = text.lower()
    return {
        section: any(kw in text_lower for kw in keywords)
        for section, keywords in section_keywords.items()
    }
