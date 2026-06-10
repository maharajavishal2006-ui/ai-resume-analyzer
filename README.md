# 🎯 AI Resume Analyzer

A professional, ATS-compatible résumé analysis tool built with **Python**, **Streamlit**, **NLP**, and **Machine Learning**.

Upload your PDF résumé, select a target job role, and instantly receive:
- An **ATS compatibility score** (0–100)
- A **skill gap analysis** against the role's requirements
- **Prioritised improvement suggestions**
- A **rich visual dashboard** powered by Plotly

---

## 📁 Project Structure

```
resume-analyzer/
│
├── app.py              # Streamlit UI — entry point
├── skill_database.py   # Master skill list + job-role requirements
├── pdf_parser.py       # PDF text extraction (pdfplumber + PyPDF2)
├── ats_calculator.py   # ATS scoring: TF-IDF + cosine similarity
├── suggestions.py      # Rule-based improvement suggestions engine
├── visualizations.py   # All Plotly figures (gauge, pie, bar, radar)
├── requirements.txt    # Python dependencies
└── README.md
```

---

## 🏗️ Project Architecture

```
PDF Upload
    │
    ▼
pdf_parser.py  ──►  raw text  ──►  section detection
                        │
                        ▼
          ats_calculator.py
          ┌──────────────────────────────────────┐
          │  1. extract_skills_from_text()        │  regex scan vs FLAT_SKILLS
          │  2. TF-IDF cosine_similarity()        │  resume vs role keywords
          │  3. section completeness ratio        │  sections present / total
          │                                      │
          │  Score = 50%·skill + 30%·kw + 20%·c  │
          └──────────────────────────────────────┘
                        │
              ┌─────────┴──────────┐
              ▼                    ▼
      suggestions.py        visualizations.py
      (rule engine)         (Plotly figures)
              │                    │
              └──────────┬─────────┘
                         ▼
                      app.py
                   (Streamlit UI)
```

---

## 🧠 ATS Scoring Logic

| Component | Weight | How it is calculated |
|-----------|--------|----------------------|
| **Skill Match** | 50 % | `skills_found ÷ skills_required` for the chosen role |
| **Keyword Relevance** | 30 % | TF-IDF cosine similarity between résumé text and the role's keyword corpus |
| **Resume Completeness** | 20 % | `sections_present ÷ total_expected_sections` |

```
Final Score = (skill_ratio × 50) + (keyword_ratio × 30) + (complete_ratio × 20)
```

Score is clamped to **[0, 100]**.

---

## 🔬 NLP Workflow

1. **Text extraction** — `pdfplumber` reads the PDF page by page; PyPDF2 is the fallback.
2. **Cleaning** — null bytes removed, whitespace normalised, blank lines collapsed.
3. **Skill extraction** — whole-word regex (`\b...\b`) matches every skill in `FLAT_SKILLS` against the lowercased résumé text.
4. **Keyword relevance** — `TfidfVectorizer` builds a TF-IDF matrix from the résumé and the role's keyword blob; cosine similarity gives a [0,1] relevance score.
5. **Keyword density** — raw word frequency after removing English stop words; top-N returned for the bar chart.

---

## 🛠️ How to Run Locally

### Prerequisites
- Python 3.9 or higher
- pip

### Steps

```bash
# 1. Clone or download the project
git clone https://github.com/your-username/resume-analyzer.git
cd resume-analyzer

# 2. Create a virtual environment (recommended)
python -m venv venv
source venv/bin/activate          # Windows: venv\Scripts\activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Launch the app
streamlit run app.py
```

Open **http://localhost:8501** in your browser.

---

## ☁️ Deploy on Streamlit Cloud

1. Push this folder to a **public GitHub repository**.
2. Go to [share.streamlit.io](https://share.streamlit.io) and sign in with GitHub.
3. Click **New app** → select your repo → set **Main file path** to `app.py`.
4. Click **Deploy** — your app will be live in ~2 minutes.

No environment variables or secrets are required for the base app.

---

## 🎯 Features

- 📄 PDF upload & automatic text extraction
- 🔍 Skill detection from a 70+ skill database across 7 categories
- 💼 7 job roles with curated required-skill lists
- 📊 ATS score (gauge + component breakdown)
- 🛠️ Skill gap: matched skills vs. missing skills
- 📋 Resume section checklist (Education, Skills, Projects, Experience, Certifications, Achievements)
- 💡 Prioritised improvement suggestions (High / Medium / Low)
- 🔬 Keyword density analysis
- 🏆 ATS ranking tier (Top Tier → Needs Work)
- ⬇️ JSON report download

---

## 🧰 Tech Stack

| Layer | Technology |
|-------|-----------|
| UI | Streamlit |
| PDF reading | pdfplumber, PyPDF2 |
| NLP / ML | scikit-learn (TF-IDF, cosine similarity) |
| Data | pandas, numpy |
| Visualisation | Plotly |

---

## 📌 Future Enhancements

- [ ] Multi-language résumé support
- [ ] GPT-powered personalised rewrite suggestions
- [ ] Side-by-side job description comparison
- [ ] LinkedIn profile URL scanning
- [ ] PDF report export
