"""Generate sample resumes (PDF) and a sample job description for trying the app.

Needs reportlab (dev only):  pip install reportlab
Run:  python make_samples.py
"""
from pathlib import Path

from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer

OUT = Path(__file__).parent / "samples"
OUT.mkdir(exist_ok=True)

JOB = """Senior Backend Engineer

About the role
We build the payments platform behind a fast-growing marketplace. You will design and run
Python services that handle millions of transactions a day.

Requirements
- 5+ years of professional software engineering experience
- Strong Python, with Django or Flask
- PostgreSQL and general SQL database design
- Experience running services on AWS with Docker
- Comfortable with REST APIs and microservices
- Code review and mentoring of other engineers

Nice to have
- Kubernetes and Terraform
- Kafka or other event streaming
- Go
"""
(OUT / "job_description.txt").write_text(JOB)

RESUMES = {
    "maya_chen.pdf": ("Maya Chen", "maya.chen@example.com | Austin, TX", [
        ("Summary", ["Backend engineer with 8 years building high-traffic payment and data services."]),
        ("Experience", [
            ("Senior Software Engineer, Brightpath Systems", "Mar 2019 \u2013 Present", [
                "Led a team of five building Python and Django services on AWS handling 4M requests a day.",
                "Migrated a monolith to microservices running in Docker and Kubernetes, cutting deploys to minutes.",
                "Designed PostgreSQL schemas and tuned queries, reducing p95 latency by 40%.",
                "Mentored four junior engineers and ran weekly code review sessions."]),
            ("Software Engineer, Lumen Retail", "Jun 2015 \u2013 Feb 2019", [
                "Built REST APIs in Flask for inventory and ordering systems.",
                "Introduced CI/CD with Jenkins and automated unit testing with pytest."]),
        ]),
        ("Education", ["B.S. Computer Science, University of Texas at Austin, 2015"]),
        ("Skills", ["Languages: Python, Go, SQL, Bash",
                    "Tools: Docker, Kubernetes, Terraform, AWS, PostgreSQL, Kafka, Git"]),
    ]),
    "daniel_okafor.pdf": ("Daniel Okafor", "daniel.okafor@example.com | Chicago, IL", [
        ("Summary", ["Data analyst moving toward engineering, comfortable with SQL and reporting."]),
        ("Experience", [
            ("Data Analyst, Northfield Insurance", "Jan 2020 \u2013 Present", [
                "Wrote SQL against PostgreSQL and Snowflake to build weekly claims reporting for finance leads.",
                "Automated data cleaning with Python and pandas, saving about ten hours a week.",
                "Built Tableau dashboards used by 40 stakeholders across the business."]),
            ("Reporting Associate, Harbor Logistics", "Aug 2017 \u2013 Dec 2019", [
                "Maintained Excel models and produced monthly operations reports."]),
        ]),
        ("Education", ["B.A. Economics, University of Illinois, 2017"]),
        ("Skills", ["Python, SQL, pandas, Tableau, Excel, PostgreSQL, Git"]),
    ]),
    "priya_raman.pdf": ("Priya Raman", "priya.raman@example.com | Seattle, WA", [
        ("Experience", [
            ("Frontend Developer, Pixel & Pine", "Sep 2022 \u2013 Present", [
                "Built responsive interfaces in React and TypeScript for e-commerce clients.",
                "Worked with designers in Figma and shipped features in two week Agile sprints."]),
            ("Intern, Cloudline", "Jun 2021 \u2013 Aug 2021", [
                "Fixed bugs in a JavaScript dashboard and wrote Jest tests."]),
        ]),
        ("Education", ["B.S. Information Systems, University of Washington, 2022"]),
        ("Skills", ["JavaScript, TypeScript, React, HTML, CSS, Git, Figma"]),
    ]),
}

base = getSampleStyleSheet()
NAME = ParagraphStyle("name", parent=base["Title"], fontName="Helvetica-Bold", fontSize=20,
                      alignment=0, spaceAfter=2)
CONTACT = ParagraphStyle("contact", parent=base["Normal"], fontSize=9.5, spaceAfter=8)
HEAD = ParagraphStyle("head", parent=base["Heading2"], fontName="Helvetica-Bold", fontSize=11,
                      spaceBefore=10, spaceAfter=3)
BODY = ParagraphStyle("body", parent=base["Normal"], fontSize=9.5, leading=12.5)
ROLE = ParagraphStyle("role", parent=BODY, fontName="Helvetica-Bold", spaceBefore=4)
BULLET = ParagraphStyle("bullet", parent=BODY, leftIndent=12, firstLineIndent=-8)

for filename, (name, contact, sections) in RESUMES.items():
    story = [Paragraph(name, NAME), Paragraph(contact, CONTACT)]
    for heading, items in sections:
        story.append(Paragraph(heading.upper(), HEAD))
        for item in items:
            if isinstance(item, tuple):
                title, dates, bullets = item
                story.append(Paragraph(f"{title}    {dates}", ROLE))
                story += [Paragraph(f"\u2022 {b}", BULLET) for b in bullets]
            else:
                story.append(Paragraph(item, BODY))
    SimpleDocTemplate(str(OUT / filename), pagesize=letter, leftMargin=54, rightMargin=54,
                      topMargin=48, bottomMargin=48).build(story)

print(f"Wrote {len(RESUMES)} resumes and job_description.txt to {OUT}")
