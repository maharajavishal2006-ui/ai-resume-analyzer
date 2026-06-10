# app.py
# ─────────────────────────────────────────────────────────────────────────────
# AI Resume Analyzer  –  main Streamlit entry point
# Run:  streamlit run app.py
# ─────────────────────────────────────────────────────────────────────────────

import io
import json
import datetime

import streamlit as st
import pandas as pd

from pdf_parser      import extract_text_from_pdf, detect_resume_sections
from skill_database  import JOB_ROLES, ALL_SKILLS
from ats_calculator  import (calculate_ats_score, extract_skills_from_text,
                             keyword_density_analysis)
from suggestions     import generate_suggestions
from visualizations  import (ats_gauge, component_bar, skill_pie,
                             top_skills_bar, keyword_density_chart,
                             sections_radar)

# ── Page config ───────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="AI Resume Analyzer",
    page_icon="🎯",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── Custom CSS ────────────────────────────────────────────────────────────────
st.markdown("""
<style>
/* Global dark background */
[data-testid="stAppViewContainer"] { background: #0a0f1e; }
[data-testid="stSidebar"]          { background: #0f172a; border-right: 1px solid #1e293b; }

/* Typography */
h1, h2, h3, h4 { color: #e2e8f0 !important; }
p, li, label   { color: #94a3b8 !important; }

/* Cards */
.metric-card {
    background: linear-gradient(135deg, #1e293b 0%, #0f172a 100%);
    border: 1px solid #334155;
    border-radius: 12px;
    padding: 18px 22px;
    margin: 6px 0;
}
.skill-tag {
    display: inline-block;
    background: #1e40af;
    color: #bfdbfe;
    border-radius: 6px;
    padding: 3px 10px;
    margin: 3px;
    font-size: 0.82rem;
}
.skill-tag.missing {
    background: #7f1d1d;
    color: #fecaca;
}
.suggestion-card {
    border-left: 4px solid;
    border-radius: 8px;
    padding: 12px 16px;
    margin: 8px 0;
    background: #1e293b;
}
.section-row { font-size: 0.95rem; padding: 4px 0; }
.score-badge {
    font-size: 1.8rem;
    font-weight: 700;
    color: #e2e8f0;
}
/* Metric deltas */
[data-testid="stMetricDelta"] { font-size: 0.8rem; }
/* Divider */
hr { border-color: #1e293b !important; }
</style>
""", unsafe_allow_html=True)


# ═════════════════════════════════════════════════════════════════════════════
# SIDEBAR
# ═════════════════════════════════════════════════════════════════════════════

with st.sidebar:
    st.markdown("## 🎯 AI Resume Analyzer")
    st.caption("ATS Compatibility · Skill Gap · Improvement Tips")
    st.divider()

    # ── Upload ────────────────────────────────────────────────────────────────
    st.markdown("### 📄 Upload Resume")
    uploaded_file = st.file_uploader(
        "PDF format only", type=["pdf"], label_visibility="collapsed"
    )

    # ── Job role ──────────────────────────────────────────────────────────────
    st.markdown("### 💼 Target Job Role")
    role = st.selectbox(
        "Select role", list(JOB_ROLES.keys()), label_visibility="collapsed"
    )
    st.caption(JOB_ROLES[role]["description"])

    st.divider()
    st.markdown(
        "<small>Built with Python · Streamlit · scikit-learn · Plotly</small>",
        unsafe_allow_html=True,
    )

    # ── Analyse button ────────────────────────────────────────────────────────
    analyse_btn = st.button("🚀 Analyse Resume", use_container_width=True,
                            type="primary")


# ═════════════════════════════════════════════════════════════════════════════
# MAIN AREA — welcome state
# ═════════════════════════════════════════════════════════════════════════════

if uploaded_file is None:
    st.markdown("## 👋 Welcome to AI Resume Analyzer")
    st.markdown("Upload your PDF résumé in the sidebar and click **Analyse Resume**.")

    col1, col2, col3 = st.columns(3)
    with col1:
        st.info("**📊 ATS Score**\n\nInstant compatibility score vs real ATS criteria")
    with col2:
        st.info("**🔍 Skill Gap Analysis**\n\nSee exactly which skills you're missing")
    with col3:
        st.info("**💡 Smart Suggestions**\n\nPrioritised tips to improve your résumé today")
    st.stop()


# ═════════════════════════════════════════════════════════════════════════════
# ANALYSIS
# ═════════════════════════════════════════════════════════════════════════════

with st.spinner("Extracting text from PDF…"):
    resume_text = extract_text_from_pdf(uploaded_file)

if not resume_text.strip():
    st.error(
        "⚠️ Could not extract text from this PDF. "
        "Make sure it is a text-based (not scanned-image) PDF and try again."
    )
    st.stop()

# Run all analysis
with st.spinner("Running ATS analysis…"):
    found_skills = extract_skills_from_text(resume_text)
    sections     = detect_resume_sections(resume_text)
    ats_result   = calculate_ats_score(resume_text, found_skills, role, sections)
    suggestions  = generate_suggestions(ats_result, sections, role, resume_text)
    freq_words   = keyword_density_analysis(resume_text, top_n=15)

score = ats_result["total_score"]


# ═════════════════════════════════════════════════════════════════════════════
# HEADER KPI ROW
# ═════════════════════════════════════════════════════════════════════════════

st.markdown(f"## 📋 Resume Analysis — *{role}*")
st.caption(f"File: `{uploaded_file.name}` · Analysed: {datetime.datetime.now().strftime('%d %b %Y, %H:%M')}")
st.divider()

kpi1, kpi2, kpi3, kpi4 = st.columns(4)
with kpi1:
    st.metric("ATS Score",        f"{score}%",
              delta=f"{score-75:+}% vs 75% target")
with kpi2:
    st.metric("Skills Matched",   f"{len(ats_result['matched_skills'])} / {len(ats_result['matched_skills']) + len(ats_result['missing_skills'])}")
with kpi3:
    st.metric("Sections Found",   f"{sum(sections.values())} / {len(sections)}")
with kpi4:
    st.metric("Suggestions",      len(suggestions))

st.divider()


# ═════════════════════════════════════════════════════════════════════════════
# TAB LAYOUT
# ═════════════════════════════════════════════════════════════════════════════

tab_overview, tab_skills, tab_suggest, tab_advanced, tab_raw = st.tabs([
    "📊 Overview",
    "🛠️ Skills",
    "💡 Suggestions",
    "🔬 Advanced",
    "📄 Raw Resume",
])


# ─────────────────────────────────────────────────────────────────────────────
# TAB 1 – Overview
# ─────────────────────────────────────────────────────────────────────────────

with tab_overview:
    col_gauge, col_comp = st.columns([1, 1])
    with col_gauge:
        st.plotly_chart(ats_gauge(score), use_container_width=True)
    with col_comp:
        st.plotly_chart(
            component_bar(
                ats_result["skill_score"],
                ats_result["keyword_score"],
                ats_result["completeness_score"],
            ),
            use_container_width=True,
        )

    col_pie, col_radar = st.columns([1, 1])
    with col_pie:
        st.plotly_chart(
            skill_pie(ats_result["matched_skills"], ats_result["missing_skills"]),
            use_container_width=True,
        )
    with col_radar:
        st.plotly_chart(sections_radar(sections), use_container_width=True)

    # Section presence table
    st.markdown("#### 📋 Resume Section Checklist")
    cols = st.columns(3)
    for i, (section, present) in enumerate(sections.items()):
        with cols[i % 3]:
            icon = "✅" if present else "❌"
            st.markdown(
                f"<div class='section-row'>{icon} <b style='color:#e2e8f0'>{section}</b></div>",
                unsafe_allow_html=True,
            )


# ─────────────────────────────────────────────────────────────────────────────
# TAB 2 – Skills
# ─────────────────────────────────────────────────────────────────────────────

with tab_skills:
    st.plotly_chart(top_skills_bar(found_skills), use_container_width=True)
    st.divider()

    col_found, col_missing = st.columns(2)
    with col_found:
        st.markdown(f"#### ✅ Skills Found ({len(found_skills)})")
        if found_skills:
            html_tags = "".join(
                f"<span class='skill-tag'>{s}</span>" for s in found_skills
            )
            st.markdown(html_tags, unsafe_allow_html=True)
        else:
            st.warning("No recognised skills detected in this résumé.")

    with col_missing:
        st.markdown(f"#### ❌ Missing Skills for *{role}* ({len(ats_result['missing_skills'])})")
        if ats_result["missing_skills"]:
            html_tags = "".join(
                f"<span class='skill-tag missing'>{s}</span>"
                for s in ats_result["missing_skills"]
            )
            st.markdown(html_tags, unsafe_allow_html=True)
        else:
            st.success("🎉 You have all required skills for this role!")

    # Skill category breakdown
    st.divider()
    st.markdown("#### 📂 Skills by Category")
    for category, skill_list in ALL_SKILLS.items():
        cat_found = [s for s in skill_list if s in found_skills]
        if cat_found:
            with st.expander(f"**{category}** — {len(cat_found)} found"):
                tags = "".join(f"<span class='skill-tag'>{s}</span>" for s in cat_found)
                st.markdown(tags, unsafe_allow_html=True)


# ─────────────────────────────────────────────────────────────────────────────
# TAB 3 – Suggestions
# ─────────────────────────────────────────────────────────────────────────────

with tab_suggest:
    if not suggestions:
        st.success("🎉 Your résumé looks great! No major issues found.")
    else:
        priority_colours = {"High": "#ef4444", "Medium": "#f59e0b", "Low": "#22c55e"}
        for s in suggestions:
            border_colour = priority_colours.get(s["priority"], "#6366f1")
            st.markdown(
                f"""<div class='suggestion-card' style='border-color:{border_colour}'>
                <b style='color:{border_colour}'>{s['icon']} [{s['priority']}] {s['title']}</b><br>
                <span style='color:#94a3b8;font-size:0.9rem'>{s['detail']}</span>
                </div>""",
                unsafe_allow_html=True,
            )


# ─────────────────────────────────────────────────────────────────────────────
# TAB 4 – Advanced
# ─────────────────────────────────────────────────────────────────────────────

with tab_advanced:
    st.markdown("#### 🔑 Keyword Density Analysis")
    st.plotly_chart(keyword_density_chart(freq_words), use_container_width=True)

    st.divider()

    # Resume ranking system (demonstration with multiple score tiers)
    st.markdown("#### 🏆 ATS Ranking Tier")
    tiers = [
        (75, 100, "🥇 Top Tier",   GREEN,  "Your résumé is well-optimised. You'll pass most ATS filters."),
        (60,  75, "🥈 Competitive", "#f59e0b", "Good résumé. Minor tweaks will push you into the top tier."),
        (40,  60, "🥉 Average",     ORANGE, "Needs improvement. Address missing skills and sections."),
        ( 0,  40, "⚠️ Needs Work",  RED,    "Significant gaps. Follow the suggestions tab to improve."),
    ]
    for low, high, label, colour, desc in tiers:
        active = low <= score < high or (high == 100 and score == 100)
        border = f"3px solid {colour}" if active else "1px solid #1e293b"
        bg     = f"background:{colour}22;" if active else ""
        st.markdown(
            f"<div style='border:{border};border-radius:8px;padding:10px 16px;margin:6px 0;{bg}'>"
            f"<b style='color:{colour}'>{label}</b> "
            f"<span style='color:#64748b;font-size:0.8rem'>({low}–{high}%)</span>"
            f"{'  ← <b>You are here</b>' if active else ''}<br>"
            f"<span style='color:#94a3b8;font-size:0.85rem'>{desc}</span></div>",
            unsafe_allow_html=True,
        )

    st.divider()

    # Download JSON report
    st.markdown("#### 📥 Download Analysis Report")
    report = {
        "file":            uploaded_file.name,
        "role":            role,
        "analysed_at":     datetime.datetime.now().isoformat(),
        "ats_score":       score,
        "skill_score":     ats_result["skill_score"],
        "keyword_score":   ats_result["keyword_score"],
        "completeness":    ats_result["completeness_score"],
        "matched_skills":  ats_result["matched_skills"],
        "missing_skills":  ats_result["missing_skills"],
        "sections":        {k: ("Present" if v else "Missing")
                            for k, v in sections.items()},
        "suggestions":     [
            {"priority": s["priority"], "title": s["title"], "detail": s["detail"]}
            for s in suggestions
        ],
        "top_keywords":    [{"word": w, "count": c} for w, c in freq_words],
    }
    st.download_button(
        label="⬇️ Download JSON Report",
        data=json.dumps(report, indent=2),
        file_name=f"ats_report_{datetime.datetime.now().strftime('%Y%m%d_%H%M')}.json",
        mime="application/json",
        use_container_width=True,
    )


# ─────────────────────────────────────────────────────────────────────────────
# TAB 5 – Raw Resume
# ─────────────────────────────────────────────────────────────────────────────

with tab_raw:
    st.markdown("#### 📄 Extracted Resume Text")
    st.caption(f"{len(resume_text.split())} words extracted")
    st.text_area("", resume_text, height=480, label_visibility="collapsed")
