# ats_calculator.py
# ─────────────────────────────────────────────────────────────────────────────
# ATS score calculation using TF-IDF + Cosine Similarity and rule-based checks.
#
# Score breakdown
# ───────────────
#   Skill Match         50 %   (skills found / skills required for role)
#   Keyword Relevance   30 %   (TF-IDF cosine similarity vs role keywords)
#   Resume Completeness 20 %   (sections present / total expected sections)
# ─────────────────────────────────────────────────────────────────────────────

import re
from typing import List, Dict, Tuple

import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from skill_database import JOB_ROLES, FLAT_SKILLS


# ── 1. Skill Extraction ───────────────────────────────────────────────────────

def extract_skills_from_text(text: str) -> List[str]:
    """
    Scan resume text for known skills (case-insensitive whole-word match).
    Returns a deduplicated list of found skill names in their canonical casing.
    """
    found = set()
    text_lower = text.lower()
    for skill in FLAT_SKILLS:
        # Escape special regex chars (e.g. "C++", "Scikit-Learn")
        pattern = r"\b" + re.escape(skill.lower()) + r"\b"
        if re.search(pattern, text_lower):
            found.add(skill)
    return sorted(found)


# ── 2. Keyword relevance via TF-IDF ──────────────────────────────────────────

def _keyword_score(resume_text: str, role: str) -> float:
    """
    Compare resume text against the role's keyword list using cosine similarity.
    Returns a float in [0, 1].
    """
    keywords = JOB_ROLES[role].get("keywords", [])
    if not keywords:
        return 0.5  # neutral if no keywords defined

    keyword_blob = " ".join(keywords)
    try:
        vec = TfidfVectorizer(stop_words="english")
        matrix = vec.fit_transform([resume_text.lower(), keyword_blob.lower()])
        score = float(cosine_similarity(matrix[0], matrix[1])[0][0])
    except Exception:
        score = 0.0
    return min(score * 3, 1.0)   # scale up — cosine on short texts is low


# ── 3. Completeness check ─────────────────────────────────────────────────────

def _completeness_score(sections: Dict[str, bool]) -> float:
    """Score = fraction of expected resume sections that are present."""
    if not sections:
        return 0.0
    present = sum(1 for v in sections.values() if v)
    return present / len(sections)


# ── 4. Main scoring function ──────────────────────────────────────────────────

def calculate_ats_score(
    resume_text: str,
    found_skills: List[str],
    role: str,
    sections: Dict[str, bool],
) -> Dict:
    """
    Compute the final ATS score and return a rich result dict.

    Returns
    -------
    {
        "total_score":          int   (0-100),
        "skill_score":          float (0-100),
        "keyword_score":        float (0-100),
        "completeness_score":   float (0-100),
        "matched_skills":       List[str],
        "missing_skills":       List[str],
        "skill_coverage_pct":   float,
    }
    """
    required = JOB_ROLES[role]["required"]
    matched  = [s for s in required if s in found_skills]
    missing  = [s for s in required if s not in found_skills]

    skill_ratio      = len(matched) / len(required) if required else 0
    keyword_ratio    = _keyword_score(resume_text, role)
    complete_ratio   = _completeness_score(sections)

    skill_component      = skill_ratio    * 50
    keyword_component    = keyword_ratio  * 30
    complete_component   = complete_ratio * 20

    total = int(round(skill_component + keyword_component + complete_component))
    total = max(0, min(100, total))   # clamp to [0, 100]

    return {
        "total_score":        total,
        "skill_score":        round(skill_ratio    * 100, 1),
        "keyword_score":      round(keyword_ratio  * 100, 1),
        "completeness_score": round(complete_ratio * 100, 1),
        "matched_skills":     matched,
        "missing_skills":     missing,
        "skill_coverage_pct": round(skill_ratio * 100, 1),
    }


# ── 5. Keyword density analysis ───────────────────────────────────────────────

def keyword_density_analysis(text: str, top_n: int = 15) -> List[Tuple[str, int]]:
    """
    Return the top_n most frequent meaningful words from the resume.
    Strips common English stop words and very short tokens.
    """
    from collections import Counter

    stop_words = {
        "the", "and", "of", "to", "a", "in", "for", "is", "on", "that",
        "by", "this", "with", "i", "you", "it", "not", "or", "be", "are",
        "from", "at", "as", "an", "was", "have", "but", "we", "they",
        "which", "your", "has", "more", "will", "my", "our", "all", "also",
    }
    words = re.findall(r"[a-zA-Z]{3,}", text.lower())
    filtered = [w for w in words if w not in stop_words]
    return Counter(filtered).most_common(top_n)
