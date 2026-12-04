"""Generate extra sample jobs and resumes (teacher, retail manager, accountant).

Needs reportlab (dev only):  pip install reportlab
Run:  python make_more_samples.py

Writes samples/jobs/*.txt and samples/resumes/*.pdf. All people are made up.
"""
from pathlib import Path

from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.platypus import Paragraph, SimpleDocTemplate

ROOT = Path(__file__).parent / "samples"
JOBS = ROOT / "jobs"
RESUMES = ROOT / "resumes"
JOBS.mkdir(parents=True, exist_ok=True)
RESUMES.mkdir(parents=True, exist_ok=True)

# --------------------------------------------------------------------------- #
# Jobs
# --------------------------------------------------------------------------- #

JOB_TEXT = {
    "elementary_teacher.txt": """3rd Grade Elementary Teacher

About the role
Lincoln Elementary is looking for a caring, organized teacher to lead a class of 24 third graders
and help every student grow as a reader, writer, and mathematician.

Requirements
- Bachelor's degree in Education and a valid teaching certification
- 3+ years of classroom teaching experience
- Strong classroom management
- Experience with lesson planning and differentiated instruction
- Phonics and early literacy skills
- Student assessment, including formative assessments to track progress
- Regular parent communication, including parent-teacher conferences

Nice to have
- Google Classroom
- ESL/ELL or special education (IEP) experience
- SMART Board
""",
    "retail_store_manager.txt": """Retail Store Manager

About the role
We are opening a new location and need a hands-on manager to run daily store operations,
lead the sales team, and keep customers happy.

Requirements
- 3+ years of retail management experience
- Leadership of a team of 10 or more associates
- Staff scheduling and day-to-day coverage
- Inventory management and ordering
- Excellent customer service and sales skills
- Cash handling and end-of-day reporting
- Budgeting and sales forecasting

Nice to have
- Staff training and onboarding
- Merchandising
- Microsoft Excel
""",
    "staff_accountant.txt": """Staff Accountant

About the role
A growing family-owned distribution company is hiring a staff accountant to keep our books
accurate and support month-end close.

Requirements
- 2+ years of accounting experience
- Bookkeeping and accounts payable
- Bank reconciliation every month
- Payroll processing
- Strong Microsoft Excel skills
- Financial analysis and budgeting

Nice to have
- QuickBooks
- GAAP knowledge
- Tax preparation
- Auditing support
""",
}
for name, text in JOB_TEXT.items():
    (JOBS / name).write_text(text)

# --------------------------------------------------------------------------- #
# Resumes. Each section is (heading, items); an item is a paragraph string or a
# role: (title line, dates, [bullets]).
# --------------------------------------------------------------------------- #

PEOPLE = {
    "aisha_rahman_teacher.pdf": ("Aisha Rahman", "aisha.rahman@example.com | Houston, TX", [
        ("Summary", ["Third grade teacher with a love of reading and a calm, well-run classroom."]),
        ("Experience", [
            ("3rd Grade Teacher, Maple Grove Elementary", "Aug 2019 \u2013 Present", [
                "Teach 24 students and keep strong classroom management with clear routines.",
                "Write weekly lesson plans and use differentiated instruction so every child can succeed.",
                "Teach phonics and guided reading groups, raising reading scores by 18% in one year.",
                "Track progress with formative assessments and meet parents at parent-teacher conferences.",
                "Run assignments and class updates through Google Classroom."]),
            ("2nd Grade Teacher, Riverside Elementary", "Aug 2016 \u2013 Jun 2019", [
                "Supported English language learners (ESL) and wrote lesson plans for a mixed-ability class.",
                "Used a SMART Board to make math lessons hands-on."]),
        ]),
        ("Education", ["B.A. Elementary Education, University of Houston, 2016",
                       "State teaching certification, grades EC-6"]),
        ("Skills", ["Classroom management, Lesson planning, Phonics, Google Classroom, ESL, SMART Board"]),
    ]),
    "omar_hassan_teacher.pdf": ("Omar Hassan", "omar.hassan@example.com | Sugar Land, TX", [
        ("Summary", ["Newer teacher who enjoys working with young readers."]),
        ("Experience", [
            ("1st Grade Teacher, Cedar Hill Elementary", "Aug 2025 \u2013 Present", [
                "Teach phonics and early reading to 20 first graders.",
                "Plan daily lesson plans and run small group instruction during reading time.",
                "Share class news with families each week."]),
            ("Teaching Assistant, Oakview Academy", "Sep 2024 \u2013 Jun 2025", [
                "Helped the lead teacher with classroom management and morning routines.",
                "Used Google Classroom to post homework."]),
        ]),
        ("Education", ["B.S. Education, University of Houston-Clear Lake, 2024",
                       "Teaching certification exam scheduled for spring"]),
        ("Skills", ["Phonics, Lesson planning, Small group instruction, Google Classroom"]),
    ]),
    "sarah_mitchell_teacher.pdf": ("Sarah Mitchell", "sarah.mitchell@example.com | Katy, TX", [
        ("Experience", [
            ("Science Teacher, Westfield Middle School", "Aug 2021 \u2013 Present", [
                "Teach seventh grade science to 120 students across five class periods.",
                "Build curriculum development units and weekly lesson plans for the whole science team.",
                "Use formative assessments and a SMART Board to check understanding during lessons.",
                "Handle classroom management for large classes of 30 students."]),
        ]),
        ("Education", ["B.S. Biology, Texas A&M University, 2020",
                       "Teaching certification, grades 7-12 science"]),
        ("Skills", ["Classroom management, Lesson planning, Curriculum development, SMART Board"]),
    ]),
    "marcus_lee_store_manager.pdf": ("Marcus Lee", "marcus.lee@example.com | Dallas, TX", [
        ("Summary", ["Retail manager who builds strong teams and steady sales."]),
        ("Experience", [
            ("Store Manager, Greenline Outfitters", "Jan 2020 \u2013 Present", [
                "Lead a team of 14 associates and handle staff scheduling for seven days a week.",
                "Manage inventory management and weekly ordering, cutting stock-outs by 30%.",
                "Grew sales 12% a year through customer service coaching and merchandising.",
                "Own the store budgeting and monthly sales forecasting.",
                "Oversee cash handling and the nightly deposit."]),
            ("Assistant Manager, Greenline Outfitters", "Mar 2016 \u2013 Dec 2019", [
                "Handled staff training for new hires and resolved customer complaints."]),
        ]),
        ("Education", ["Associate degree in Business, Dallas College, 2016"]),
        ("Skills", ["Leadership, Staff scheduling, Inventory management, Merchandising, Microsoft Excel"]),
    ]),
    "fatima_noor_assistant_manager.pdf": ("Fatima Noor", "fatima.noor@example.com | Austin, TX", [
        ("Experience", [
            ("Assistant Manager, Sunny Day Gifts", "Jan 2025 \u2013 Present", [
                "Help open and close the store and support customer service on busy weekends.",
                "Count the register and take care of cash handling each shift.",
                "Show new associates how to ring up sales and stock shelves."]),
            ("Sales Associate, Sunny Day Gifts", "Jun 2023 \u2013 Dec 2024", [
                "Helped customers find gifts and met weekly sales goals.",
                "Kept shelves full and helped with inventory management counts."]),
        ]),
        ("Education", ["High school diploma, Westlake High School, 2023"]),
        ("Skills", ["Customer service, Sales, Cash handling"]),
    ]),
    "daniel_brooks_cashier.pdf": ("Daniel Brooks", "daniel.brooks@example.com | Plano, TX", [
        ("Experience", [
            ("Cashier, Fresh Corner Market", "Mar 2025 \u2013 Present", [
                "Run the register and greet customers during busy lunch hours.",
                "Bag groceries and help keep the front end clean and organized."]),
        ]),
        ("Education", ["High school diploma, Plano East High School, 2024"]),
        ("Skills", ["Customer service, Cash handling"]),
    ]),
    "priya_nair_accountant.pdf": ("Priya Nair", "priya.nair@example.com | Houston, TX", [
        ("Summary", ["Accountant who keeps books clean and closes the month on time."]),
        ("Experience", [
            ("Senior Accountant, Delta Freight Co.", "Feb 2021 \u2013 Present", [
                "Own accounting for three entities, including bank reconciliation and month-end close.",
                "Run accounts payable and weekly payroll for 85 employees.",
                "Build Microsoft Excel models for financial analysis and annual budgeting.",
                "Support the yearly auditing process and follow GAAP on all entries."]),
            ("Staff Accountant, Summit Supply", "Jul 2018 \u2013 Jan 2021", [
                "Handled bookkeeping in QuickBooks and prepared tax returns for small clients."]),
        ]),
        ("Education", ["B.B.A. Accounting, University of Houston, 2018"]),
        ("Skills", ["QuickBooks, GAAP, Payroll, Microsoft Excel, Tax preparation"]),
    ]),
    "jacob_ellis_bookkeeper.pdf": ("Jacob Ellis", "jacob.ellis@example.com | Spring, TX", [
        ("Experience", [
            ("Bookkeeper, Ellis & Sons Plumbing", "Mar 2023 \u2013 Present", [
                "Do bookkeeping and accounts payable for a 20-person company using QuickBooks.",
                "Run payroll every two weeks and file the payroll reports.",
                "Keep Microsoft Excel sheets for job costs."]),
        ]),
        ("Education", ["Associate degree in Accounting, Lone Star College, 2022"]),
        ("Skills", ["Bookkeeping, QuickBooks, Payroll, Accounts payable"]),
    ]),
    "hannah_cole_office_assistant.pdf": ("Hannah Cole", "hannah.cole@example.com | Conroe, TX", [
        ("Experience", [
            ("Office Assistant, Bright Smile Dental", "Sep 2025 \u2013 Present", [
                "Answer phones, greet patients, and keep the front desk organized.",
                "Use Microsoft Excel to track supply orders and appointments."]),
        ]),
        ("Education", ["High school diploma, Conroe High School, 2025"]),
        ("Skills", ["Customer service, Microsoft Excel"]),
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


def esc(text: str) -> str:
    return text.replace("&", "&amp;")


for filename, (name, contact, sections) in PEOPLE.items():
    story = [Paragraph(name, NAME), Paragraph(contact, CONTACT)]
    for heading, items in sections:
        story.append(Paragraph(heading.upper(), HEAD))
        for item in items:
            if isinstance(item, tuple):
                title, dates, bullets = item
                story.append(Paragraph(f"{esc(title)}    {dates}", ROLE))
                story += [Paragraph(f"\u2022 {esc(b)}", BULLET) for b in bullets]
            else:
                story.append(Paragraph(esc(item), BODY))
    SimpleDocTemplate(str(RESUMES / filename), pagesize=letter, leftMargin=54, rightMargin=54,
                      topMargin=48, bottomMargin=48).build(story)

print(f"Wrote {len(JOB_TEXT)} jobs to {JOBS} and {len(PEOPLE)} resumes to {RESUMES}")
