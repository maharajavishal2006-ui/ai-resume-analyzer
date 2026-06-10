# skill_database.py
# ─────────────────────────────────────────────────────────────────────────────
# Central repository for all skills and job-role skill requirements.
# Add new skills or roles here without touching any other file.
# ─────────────────────────────────────────────────────────────────────────────

# ── Master skill list (used for extraction scanning) ─────────────────────────
ALL_SKILLS = {
    "Programming":  ["Python", "Java", "C++", "C", "JavaScript", "TypeScript",
                     "Go", "Rust", "Kotlin", "Swift", "R", "Scala", "PHP", "Ruby"],
    "Web":          ["HTML", "CSS", "React", "Node.js", "Angular", "Vue.js",
                     "Next.js", "Django", "Flask", "FastAPI", "Spring Boot", "Express.js"],
    "Database":     ["MySQL", "PostgreSQL", "MongoDB", "SQLite", "Redis",
                     "Cassandra", "Oracle", "SQL Server", "Firebase", "DynamoDB"],
    "AI/ML":        ["Machine Learning", "Deep Learning", "TensorFlow", "PyTorch",
                     "NLP", "Scikit-Learn", "Keras", "OpenCV", "Pandas", "NumPy",
                     "Matplotlib", "Seaborn", "Hugging Face", "LangChain", "RAG"],
    "Cloud/DevOps": ["Git", "GitHub", "Docker", "Kubernetes", "AWS", "Azure",
                     "GCP", "Linux", "CI/CD", "Jenkins", "Terraform", "Ansible"],
    "Data":         ["Power BI", "Tableau", "Excel", "Hadoop", "Spark",
                     "Airflow", "dbt", "Looker", "BigQuery", "Snowflake"],
    "Soft Skills":  ["Communication", "Leadership", "Teamwork", "Problem Solving",
                     "Agile", "Scrum", "Project Management", "Time Management"],
}

# Flattened list – convenient for scanning resume text
FLAT_SKILLS = [skill for skills in ALL_SKILLS.values() for skill in skills]


# ── Job-role skill requirements ───────────────────────────────────────────────
JOB_ROLES = {
    "Software Engineer": {
        "required": ["Python", "Java", "C++", "Git", "GitHub", "Linux",
                     "Docker", "SQL", "PostgreSQL", "Agile"],
        "description": "Builds and maintains software systems end-to-end.",
        "keywords":    ["software development", "algorithms", "data structures",
                        "system design", "code review", "REST API", "unit testing"],
    },
    "Data Scientist": {
        "required": ["Python", "Machine Learning", "Deep Learning", "NLP",
                     "TensorFlow", "PyTorch", "Scikit-Learn", "Pandas", "NumPy",
                     "SQL", "Matplotlib", "Statistics"],
        "description": "Extracts insights from data using statistical & ML methods.",
        "keywords":    ["data analysis", "statistical modeling", "feature engineering",
                        "A/B testing", "data pipeline", "hypothesis testing", "EDA"],
    },
    "Data Analyst": {
        "required": ["Python", "SQL", "Excel", "Tableau", "Power BI",
                     "Pandas", "NumPy", "MySQL", "PostgreSQL"],
        "description": "Analyses data and surfaces business insights via dashboards.",
        "keywords":    ["data visualization", "reporting", "business intelligence",
                        "KPI", "dashboard", "pivot table", "data cleaning"],
    },
    "Machine Learning Engineer": {
        "required": ["Python", "TensorFlow", "PyTorch", "Scikit-Learn",
                     "Machine Learning", "Deep Learning", "Docker", "AWS",
                     "Git", "MLOps", "Kubernetes"],
        "description": "Deploys and scales ML models into production systems.",
        "keywords":    ["model deployment", "MLOps", "feature store", "model serving",
                        "pipeline", "inference", "fine-tuning", "LLM"],
    },
    "Full Stack Developer": {
        "required": ["JavaScript", "React", "Node.js", "HTML", "CSS",
                     "MongoDB", "PostgreSQL", "Git", "Docker", "REST API"],
        "description": "Develops both client-side and server-side of web applications.",
        "keywords":    ["full stack", "web application", "REST API", "frontend",
                        "backend", "database design", "responsive design"],
    },
    "Frontend Developer": {
        "required": ["HTML", "CSS", "JavaScript", "TypeScript", "React",
                     "Angular", "Vue.js", "Git", "Responsive Design"],
        "description": "Crafts pixel-perfect, accessible user interfaces.",
        "keywords":    ["UI/UX", "responsive", "accessibility", "component", "state management",
                        "performance", "cross-browser", "web design"],
    },
    "Backend Developer": {
        "required": ["Python", "Java", "Node.js", "Django", "Flask",
                     "PostgreSQL", "MySQL", "Redis", "Docker", "REST API", "Git"],
        "description": "Builds robust APIs, services, and data layer logic.",
        "keywords":    ["server-side", "API design", "microservices", "authentication",
                        "caching", "message queue", "scalability", "ORM"],
    },
}
