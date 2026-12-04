"""Skill dictionary and matching helpers.

Each entry is either a plain string or a tuple: (display name, *aliases).
Aliases are lowercase. The display name is also matched (lowercased).
To teach the app a new skill, add it to the right category below.
"""
from __future__ import annotations

import re
from functools import lru_cache

CATEGORIES: dict[str, list] = {
    "Languages": [
        "Python", "Java", ("JavaScript", "js", "ecmascript"), ("TypeScript",),
        ("C++", "cpp"), ("C#", "csharp"), ("Go", "golang"), "Rust", "Ruby", "PHP",
        "Swift", "Kotlin", "Scala", ("R", "r programming", "rstudio"),
        ("C", "c programming"), "MATLAB", "Perl", "Dart", "SAS", "VBA",
        ("Bash", "shell scripting", "bash scripting", "shell script"),
        "SQL", ("HTML", "html5"), ("CSS", "css3"), "Objective-C",
    ],
    "Frameworks & libraries": [
        ("React", "react.js", "reactjs"), ("Angular", "angularjs"),
        ("Vue", "vue.js", "vuejs"), ("Next.js", "nextjs"),
        ("Node.js", "nodejs"), ("Express.js", "expressjs"),
        "Django", "Flask", "FastAPI", ("Spring Boot", "springboot", "spring framework"),
        (".NET", "dotnet", ".net core", "asp.net"), ("Rails", "ruby on rails"),
        "Laravel", "jQuery", "Redux", ("Tailwind", "tailwindcss"), "Bootstrap",
        "pandas", "NumPy", ("scikit-learn", "sklearn", "scikit learn"),
        "TensorFlow", "PyTorch", "Keras", ("Apache Spark", "pyspark"),
        "Hadoop", ("Kafka", "apache kafka"), ("Airflow", "apache airflow"), "dbt",
    ],
    "Databases": [
        ("PostgreSQL", "postgres", "psql"), "MySQL", "SQLite", ("MongoDB", "mongo"),
        "Redis", ("Elasticsearch", "elastic search", "opensearch"), "Cassandra",
        "DynamoDB", ("Oracle", "oracle db", "oracle database"),
        ("SQL Server", "mssql", "microsoft sql server"), "Snowflake", "BigQuery",
        "Redshift", "Neo4j",
    ],
    "Cloud & DevOps": [
        ("AWS", "amazon web services"), ("Azure", "microsoft azure"),
        ("GCP", "google cloud", "google cloud platform"), "Docker",
        ("Kubernetes", "k8s"), "Terraform", "Ansible", "Jenkins",
        ("CI/CD", "cicd", "continuous integration", "continuous delivery",
         "continuous deployment"),
        ("GitHub Actions",), ("GitLab CI", "gitlab ci/cd"), "Git", "Linux",
        "Nginx", "Prometheus", "Grafana", "Datadog", "Serverless",
        ("AWS Lambda", "lambda functions"),
    ],
    "Data & AI": [
        ("Machine learning", "ml"), "Deep learning",
        ("NLP", "natural language processing"), "Computer vision",
        ("Data analysis", "data analytics", "data analyst"),
        "Data engineering", ("ETL", "elt"), "Tableau", ("Power BI", "powerbi"),
        ("Excel", "microsoft excel", "ms excel", "advanced excel", "excel spreadsheets", "excel formulas"), "Looker",
        ("Statistics", "statistical analysis", "statistical modeling"),
        ("A/B testing", "ab testing", "a/b tests"),
        ("LLMs", "llm", "large language models"), "Data visualization",
    ],
    "Practices & tools": [
        "Agile", "Scrum", "Kanban", "Jira",
        ("REST APIs", "rest api", "restful", "restful api", "restful apis",
         "rest services"),
        "GraphQL", ("Microservices", "micro-services", "microservice"),
        ("TDD", "test-driven development", "test driven development"),
        ("Unit testing", "unit tests"), "pytest", "JUnit", "Selenium", "Cypress",
        "Jest", ("Code review", "code reviews"), "System design",
        ("API design",), "OAuth", "Figma", ("UX design", "ux"), ("UI design", "ui"),
    ],
    "Teaching": [
        ("Classroom management", "behavior management", "behaviour management"),
        ("Lesson planning", "lesson plans", "lesson plan"),
        ("Differentiated instruction", "differentiation"),
        "Phonics",
        ("Early literacy", "literacy instruction", "reading instruction", "guided reading"),
        ("Student assessment", "student assessments", "formative assessment",
         "formative assessments", "progress monitoring"),
        ("Curriculum development", "curriculum design"),
        ("Parent communication", "parent-teacher conferences", "parent teacher conferences"),
        ("Google Classroom",), ("Special education", "iep", "ieps"),
        ("ESL/ELL", "esl", "ell", "english language learners"),
        ("Small group instruction", "small-group instruction", "small groups"),
        ("SMART Board", "smartboard", "interactive whiteboard"),
        ("Teaching certification", "teaching certificate", "teaching license",
         "teacher certification"),
        ("Social-emotional learning", "sel"),
    ],
    "Business & people": [
        ("Project management", "project manager"),
        ("Stakeholder management", "stakeholder engagement"),
        ("Leadership", "team lead", "led a team", "led teams", "team leadership"),
        ("Mentoring", "mentored", "mentorship", "mentor"),
        ("Cross-functional", "cross functional"), ("Product management", "product manager"),
        ("Customer service", "customer support"), "Sales", "Marketing", "SEO",
        ("Financial analysis", "financial modeling"), "Budgeting", "Forecasting",
        "Recruiting", "Accounting", ("Public speaking", "presentations"),
        "Bookkeeping", "QuickBooks", "Payroll",
        ("Accounts payable", "accounts receivable"),
        ("Reconciliation", "bank reconciliation", "account reconciliation"),
        ("Tax preparation", "tax returns"), "GAAP", ("Auditing", "audit"),
        ("Inventory management", "inventory control"), ("Cash handling", "cash register"),
        ("Staff scheduling", "scheduling staff", "employee scheduling"),
        ("Staff training", "training new hires", "trained new hires"),
        ("Conflict resolution", "resolving conflicts"), "Merchandising",
    ],
}

# Single letters and everyday words that would match everywhere ("go", "excel in").
# They only count when written exactly like this as an item in a list
# ("Python, Go, SQL"), or via one of their longer aliases.
LIST_ONLY = {"Go", "R", "C", "Excel"}

_LIST_ITEM = r"(?:^[-*\u2013\u2022]?|[,;:|/\u2022\u00b7(])\s*{tok}\s*(?=[,;|/)]|$)"


def _names(entry) -> tuple[str, ...]:
    return (entry,) if isinstance(entry, str) else tuple(entry)


def _boundary(alias: str) -> re.Pattern:
    return re.compile(rf"(?<![a-z0-9+#]){re.escape(alias)}(?![a-z0-9+#])")


SKILL_CATEGORY: dict[str, str] = {}
ALIAS_TO_SKILL: dict[str, str] = {}
for _cat, _entries in CATEGORIES.items():
    for _entry in _entries:
        _n = _names(_entry)
        SKILL_CATEGORY[_n[0]] = _cat
        for _alias in {_n[0].lower(), *_n[1:]}:
            ALIAS_TO_SKILL[_alias] = _n[0]


@lru_cache(maxsize=1)
def _matchers():
    out = []
    for entries in CATEGORIES.values():
        for entry in entries:
            names = _names(entry)
            display = names[0]
            aliases = set(names[1:])
            if display not in LIST_ONLY:
                aliases.add(display.lower())
            plain = [_boundary(a) for a in sorted(aliases)]
            listed = (
                re.compile(_LIST_ITEM.format(tok=re.escape(display)), re.M)
                if display in LIST_ONLY else None
            )
            out.append((display, plain, listed))
    return out


def flatten(text: str) -> str:
    """Lowercase and collapse whitespace so multi-word skills match across line wraps."""
    return re.sub(r"\s+", " ", text.lower())


def find_skills(text: str) -> set[str]:
    """Return the display names of every dictionary skill found in text."""
    flat = flatten(text)
    found = set()
    for display, plain, listed in _matchers():
        if any(p.search(flat) for p in plain) or (listed and listed.search(text)):
            found.add(display)
    return found


def canonical_name(keyword: str) -> str:
    """Map a user-typed keyword onto a dictionary skill if there is one."""
    return ALIAS_TO_SKILL.get(keyword.strip().lower(), keyword.strip())


def has_keyword(flat_text: str, keyword: str) -> bool:
    """Match a custom keyword that isn't in the dictionary."""
    return bool(_boundary(keyword.strip().lower()).search(flat_text))
