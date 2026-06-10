# suggestions.py
# ─────────────────────────────────────────────────────────────────────────────
# Rule-based engine that turns analysis results into actionable suggestions.
# All logic lives here so app.py stays clean.
# ─────────────────────────────────────────────────────────────────────────────

from typing import List, Dict


def generate_suggestions(
    ats_result: Dict,
    sections: Dict[str, bool],
    role: str,
    resume_text: str,
) -> List[Dict]:
    """
    Produce a prioritised list of improvement suggestions.

    Each item is:
    {
        "priority": "High" | "Medium" | "Low",
        "icon":     emoji string,
        "title":    short headline,
        "detail":   one-sentence actionable advice,
    }
    """
    suggestions = []
    text_lower = resume_text.lower()
    score = ats_result["total_score"]
    missing = ats_result["missing_skills"]

    # ── Skill gaps ────────────────────────────────────────────────────────────
    if len(missing) >= 5:
        suggestions.append({
            "priority": "High",
            "icon": "🔴",
            "title": f"Add {len(missing)} missing skills for {role}",
            "detail": f"Your resume lacks: {', '.join(missing[:5])}{'…' if len(missing) > 5 else ''}. "
                      "Add them to a 'Skills' section or demonstrate them in project descriptions.",
        })
    elif missing:
        suggestions.append({
            "priority": "Medium",
            "icon": "🟡",
            "title": f"Strengthen skill coverage ({len(missing)} gaps)",
            "detail": f"Consider adding: {', '.join(missing)}.",
        })

    # ── Missing sections ──────────────────────────────────────────────────────
    for section, present in sections.items():
        if not present:
            priority_map = {
                "Experience":     ("High",   "🔴"),
                "Skills":         ("High",   "🔴"),
                "Education":      ("High",   "🔴"),
                "Projects":       ("Medium", "🟡"),
                "Certifications": ("Medium", "🟡"),
                "Achievements":   ("Low",    "🟢"),
            }
            p, icon = priority_map.get(section, ("Low", "🟢"))
            suggestions.append({
                "priority": p,
                "icon": icon,
                "title": f"Add a '{section}' section",
                "detail": f"Recruiters and ATS systems scan for a dedicated {section} section. "
                          "Its absence can lower your ranking.",
            })

    # ── Quantified achievements ───────────────────────────────────────────────
    has_numbers = any(char.isdigit() for char in resume_text)
    if not has_numbers:
        suggestions.append({
            "priority": "High",
            "icon": "📊",
            "title": "Quantify your achievements",
            "detail": "Add numbers wherever possible (e.g. 'Reduced load time by 40%', "
                      "'Led a team of 5 engineers'). Metrics make bullet points credible.",
        })

    # ── Action verbs ──────────────────────────────────────────────────────────
    power_verbs = ["developed", "built", "designed", "led", "implemented",
                   "optimised", "optimized", "delivered", "created", "managed",
                   "deployed", "automated", "improved", "launched", "architected"]
    verb_count = sum(1 for v in power_verbs if v in text_lower)
    if verb_count < 3:
        suggestions.append({
            "priority": "Medium",
            "icon": "✍️",
            "title": "Use stronger action verbs",
            "detail": "Start bullet points with powerful verbs like Developed, Architected, "
                      "Deployed, Automated. They signal ownership and impact.",
        })

    # ── Overall score tips ────────────────────────────────────────────────────
    if score < 40:
        suggestions.append({
            "priority": "High",
            "icon": "🚨",
            "title": "Significant ATS optimisation needed",
            "detail": "Your score is below 40. Focus on adding the required skills and "
                      "all core sections first — that alone will raise your score substantially.",
        })
    elif score < 60:
        suggestions.append({
            "priority": "Medium",
            "icon": "⚠️",
            "title": "Mirror the job description language",
            "detail": "ATS parsers match exact phrases. Copy key terms verbatim from the target "
                      "job description (e.g. 'REST API', 'CI/CD', 'cross-functional') into your résumé.",
        })

    # ── Certifications nudge ──────────────────────────────────────────────────
    if not sections.get("Certifications", True):
        suggestions.append({
            "priority": "Low",
            "icon": "🎓",
            "title": "Add relevant certifications",
            "detail": "Free/low-cost certs (AWS Cloud Practitioner, Google Data Analytics, "
                      "freeCodeCamp) demonstrate initiative and satisfy ATS keyword checks.",
        })

    # ── LinkedIn / GitHub ─────────────────────────────────────────────────────
    has_linkedin = "linkedin" in text_lower
    has_github   = "github" in text_lower
    if not has_linkedin or not has_github:
        missing_profiles = []
        if not has_linkedin: missing_profiles.append("LinkedIn")
        if not has_github:   missing_profiles.append("GitHub")
        suggestions.append({
            "priority": "Low",
            "icon": "🔗",
            "title": f"Add your {' & '.join(missing_profiles)} profile(s)",
            "detail": "Hiring managers verify candidates online. A GitHub with live projects "
                      "and an up-to-date LinkedIn profile strengthen your application.",
        })

    # Sort: High → Medium → Low
    order = {"High": 0, "Medium": 1, "Low": 2}
    suggestions.sort(key=lambda x: order[x["priority"]])
    return suggestions
