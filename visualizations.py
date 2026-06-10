# visualizations.py
# ─────────────────────────────────────────────────────────────────────────────
# Every Plotly figure used in the dashboard lives here.
# Functions return fig objects — app.py calls st.plotly_chart(fig).
# ─────────────────────────────────────────────────────────────────────────────

import plotly.graph_objects as go
import plotly.express as px
import pandas as pd
from typing import List, Tuple, Dict


# ── Colour palette ────────────────────────────────────────────────────────────
GREEN  = "#22c55e"
YELLOW = "#f59e0b"
ORANGE = "#f97316"
RED    = "#ef4444"
BLUE   = "#3b82f6"
INDIGO = "#6366f1"
PURPLE = "#a855f7"
GREY   = "#94a3b8"
BG     = "rgba(0,0,0,0)"   # transparent background


def _score_colour(score: int) -> str:
    if score >= 75: return GREEN
    if score >= 50: return YELLOW
    if score >= 30: return ORANGE
    return RED


# ── 1. ATS Score Gauge ────────────────────────────────────────────────────────

def ats_gauge(score: int) -> go.Figure:
    colour = _score_colour(score)
    label  = ("Excellent" if score >= 75 else
              "Good"      if score >= 60 else
              "Average"   if score >= 45 else
              "Poor")

    fig = go.Figure(go.Indicator(
        mode  = "gauge+number+delta",
        value = score,
        delta = {"reference": 75, "increasing": {"color": GREEN}},
        number= {"suffix": "%", "font": {"size": 42, "color": colour}},
        title = {"text": f"ATS Score — <b>{label}</b>",
                 "font": {"size": 16, "color": "#cbd5e1"}},
        gauge = {
            "axis":  {"range": [0, 100], "tickwidth": 1,
                      "tickcolor": "#475569", "tickfont": {"color": "#94a3b8"}},
            "bar":   {"color": colour, "thickness": 0.3},
            "bgcolor": "#1e293b",
            "borderwidth": 2,
            "bordercolor": "#334155",
            "steps": [
                {"range": [0,  30], "color": "#3f1f1f"},
                {"range": [30, 50], "color": "#3f2d0f"},
                {"range": [50, 75], "color": "#1f3020"},
                {"range": [75,100], "color": "#1a2f2a"},
            ],
            "threshold": {
                "line":  {"color": GREEN, "width": 3},
                "thickness": 0.8,
                "value": 75,
            },
        },
    ))
    fig.update_layout(
        paper_bgcolor=BG, plot_bgcolor=BG,
        height=280, margin=dict(t=40, b=20, l=30, r=30),
    )
    return fig


# ── 2. Score component bar chart ──────────────────────────────────────────────

def component_bar(skill_s: float, keyword_s: float, complete_s: float) -> go.Figure:
    categories = ["Skill Match<br>(50% weight)",
                  "Keyword Match<br>(30% weight)",
                  "Completeness<br>(20% weight)"]
    values     = [skill_s, keyword_s, complete_s]
    colours    = [_score_colour(int(v)) for v in values]

    fig = go.Figure(go.Bar(
        x=categories, y=values,
        marker_color=colours,
        text=[f"{v:.1f}%" for v in values],
        textposition="outside",
        textfont={"color": "#e2e8f0", "size": 13},
    ))
    fig.update_layout(
        paper_bgcolor=BG, plot_bgcolor="#0f172a",
        yaxis=dict(range=[0, 110], gridcolor="#1e293b",
                   tickfont={"color": "#94a3b8"}, showgrid=True),
        xaxis=dict(tickfont={"color": "#cbd5e1"}),
        title=dict(text="Score Breakdown by Component",
                   font={"color": "#e2e8f0", "size": 14}),
        height=300, margin=dict(t=50, b=30, l=30, r=30),
        bargap=0.4,
    )
    return fig


# ── 3. Skill coverage pie chart ───────────────────────────────────────────────

def skill_pie(matched: List[str], missing: List[str]) -> go.Figure:
    labels = ["Skills Matched", "Skills Missing"]
    values = [len(matched), len(missing)]
    colours= [GREEN, "#ef4444"]

    fig = go.Figure(go.Pie(
        labels=labels, values=values,
        marker=dict(colors=colours,
                    line=dict(color="#0f172a", width=2)),
        hole=0.55,
        textinfo="label+percent",
        textfont={"color": "#e2e8f0", "size": 13},
        hovertemplate="%{label}: %{value}<extra></extra>",
    ))
    fig.add_annotation(
        text=f"<b>{len(matched)}/{len(matched)+len(missing)}</b>",
        x=0.5, y=0.5, showarrow=False,
        font={"size": 22, "color": "#e2e8f0"},
    )
    fig.update_layout(
        paper_bgcolor=BG,
        title=dict(text="Skill Coverage",
                   font={"color": "#e2e8f0", "size": 14}),
        legend=dict(font={"color": "#94a3b8"}),
        height=300, margin=dict(t=50, b=10, l=10, r=10),
        showlegend=True,
    )
    return fig


# ── 4. Top skills horizontal bar ─────────────────────────────────────────────

def top_skills_bar(found_skills: List[str]) -> go.Figure:
    """Horizontal bar chart of skills found in the résumé."""
    if not found_skills:
        fig = go.Figure()
        fig.update_layout(
            paper_bgcolor=BG, plot_bgcolor="#0f172a", height=200,
            title=dict(text="No skills detected", font={"color": "#94a3b8"}),
        )
        return fig

    # Assign each skill a colour by its first letter (simple dispersion)
    palette = [BLUE, INDIGO, PURPLE, GREEN, YELLOW, ORANGE]
    colours  = [palette[i % len(palette)] for i in range(len(found_skills))]

    fig = go.Figure(go.Bar(
        x=list(range(len(found_skills))),
        y=[1] * len(found_skills),          # uniform height
        marker_color=colours,
        text=found_skills,
        textposition="inside",
        insidetextanchor="middle",
        textfont={"color": "#fff", "size": 11},
        hovertemplate="%{text}<extra></extra>",
    ))
    fig.update_layout(
        paper_bgcolor=BG, plot_bgcolor="#0f172a",
        xaxis=dict(showticklabels=False, showgrid=False),
        yaxis=dict(showticklabels=False, showgrid=False, range=[0, 1.5]),
        title=dict(text=f"Skills Detected in Résumé ({len(found_skills)} total)",
                   font={"color": "#e2e8f0", "size": 14}),
        height=130, margin=dict(t=50, b=10, l=10, r=10),
    )
    return fig


# ── 5. Keyword frequency bar ──────────────────────────────────────────────────

def keyword_density_chart(freq_pairs: List[Tuple[str, int]]) -> go.Figure:
    if not freq_pairs:
        return go.Figure()

    words  = [p[0] for p in freq_pairs]
    counts = [p[1] for p in freq_pairs]
    colours= [BLUE if i % 2 == 0 else INDIGO for i in range(len(words))]

    fig = go.Figure(go.Bar(
        x=words, y=counts,
        marker_color=colours,
        text=counts, textposition="outside",
        textfont={"color": "#e2e8f0"},
    ))
    fig.update_layout(
        paper_bgcolor=BG, plot_bgcolor="#0f172a",
        yaxis=dict(gridcolor="#1e293b", tickfont={"color": "#94a3b8"}),
        xaxis=dict(tickfont={"color": "#cbd5e1"}, tickangle=-30),
        title=dict(text="Top Keywords by Frequency",
                   font={"color": "#e2e8f0", "size": 14}),
        height=340, margin=dict(t=50, b=80, l=30, r=30),
    )
    return fig


# ── 6. Section presence radar ─────────────────────────────────────────────────

def sections_radar(sections: Dict[str, bool]) -> go.Figure:
    labels  = list(sections.keys())
    values  = [1 if v else 0 for v in sections.values()]
    # close the polygon
    labels.append(labels[0])
    values.append(values[0])

    fig = go.Figure(go.Scatterpolar(
        r=values, theta=labels,
        fill="toself",
        fillcolor="rgba(99,102,241,0.25)",
        line=dict(color=INDIGO, width=2),
        marker=dict(color=[GREEN if v else RED for v in values], size=8),
        hovertemplate="%{theta}: %{r}<extra></extra>",
    ))
    fig.update_layout(
        polar=dict(
            bgcolor="#0f172a",
            radialaxis=dict(visible=True, range=[0,1],
                            tickfont={"color": "#475569"}, showgrid=True,
                            gridcolor="#1e293b"),
            angularaxis=dict(tickfont={"color": "#cbd5e1"}, gridcolor="#1e293b"),
        ),
        paper_bgcolor=BG,
        title=dict(text="Resume Section Coverage",
                   font={"color": "#e2e8f0", "size": 14}),
        height=340, margin=dict(t=50, b=20, l=30, r=30),
        showlegend=False,
    )
    return fig
