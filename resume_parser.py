"""Turn a PDF resume into structured data using plain text rules.

No machine learning here: PDF text extraction, heading detection, regular
expressions for dates and contact details, and a skill dictionary.
"""
from __future__ import annotations

import io
import re
import unicodedata
from dataclasses import dataclass, field
from datetime import date

from pypdf import PdfReader

from skills import SKILL_CATEGORY, find_skills, flatten


class ResumeError(Exception):
    """Raised when a file can't be turned into usable resume text."""


# --------------------------------------------------------------------------- #
# PDF -> text
# --------------------------------------------------------------------------- #

def extract_text(data: bytes) -> str:
    try:
        reader = PdfReader(io.BytesIO(data))
        if reader.is_encrypted and not reader.decrypt(""):
            raise ResumeError("This PDF is password protected.")
        pages = []
        for page in reader.pages:
            try:
                pages.append(page.extract_text() or "")
            except Exception:  # one bad page shouldn't sink the whole file
                pages.append("")
    except ResumeError:
        raise
    except Exception as exc:
        raise ResumeError("Could not open this file as a PDF.") from exc

    text = clean_text("\n".join(pages))
    if len(text) < 80:
        raise ResumeError(
            "No readable text found. This looks like a scanned image; run OCR on it first."
        )
    return text


def clean_text(text: str) -> str:
    text = unicodedata.normalize("NFKC", text).replace("\r", "\n")
    lines = [re.sub(r"[ \t]+", " ", ln).strip() for ln in text.split("\n")]
    return re.sub(r"\n{3,}", "\n\n", "\n".join(lines)).strip()


# --------------------------------------------------------------------------- #
# Sections
# --------------------------------------------------------------------------- #

_HEADINGS = {
    "experience": [
        "experience", "work experience", "professional experience", "employment",
        "employment history", "work history", "career history", "relevant experience",
        "professional background", "experience and projects",
    ],
    "education": ["education", "academic background", "education and training", "qualifications"],
    "skills": [
        "skills", "technical skills", "core competencies", "key skills", "skills and tools",
        "technologies", "tools and technologies", "technical proficiencies", "skills summary",
    ],
    "summary": ["summary", "professional summary", "profile", "objective", "about me",
                "career objective", "career summary"],
    "projects": ["projects", "personal projects", "selected projects"],
    "other": ["certifications", "certificates", "licenses and certifications", "awards",
              "publications", "interests", "references", "volunteer experience",
              "activities", "honors and awards"],
}
_HEADING_LOOKUP = {h: name for name, hs in _HEADINGS.items() for h in hs}


def _heading_key(line: str) -> str | None:
    s = re.sub(r"\s+", " ", line.strip().rstrip(":").lower().replace("&", "and"))
    return _HEADING_LOOKUP.get(s) if 0 < len(s) <= 40 else None


def split_sections(text: str) -> dict[str, str]:
    sections: dict[str, list[str]] = {"header": []}
    current = "header"
    for line in text.split("\n"):
        key = _heading_key(line)
        if key:
            current = key
            sections.setdefault(current, [])
        else:
            sections[current].append(line)
    return {k: "\n".join(v).strip() for k, v in sections.items()}


# --------------------------------------------------------------------------- #
# Dates and work history
# --------------------------------------------------------------------------- #

_MONTHS = {m: i for i, m in enumerate(
    ["jan", "feb", "mar", "apr", "may", "jun", "jul", "aug", "sep", "oct", "nov", "dec"], 1)}
_MONTH = (r"(?:jan(?:uary)?|feb(?:ruary)?|mar(?:ch)?|apr(?:il)?|may|june?|july?|aug(?:ust)?|"
          r"sep(?:t(?:ember)?)?|oct(?:ober)?|nov(?:ember)?|dec(?:ember)?)\.?")


def _date_pat(p: str) -> str:
    return (rf"(?:(?P<{p}mon>{_MONTH})\s*,?\s*(?P<{p}y1>(?:19|20)\d{{2}})"
            rf"|(?P<{p}num>\d{{1,2}})\s*/\s*(?P<{p}y2>(?:19|20)\d{{2}})"
            rf"|(?P<{p}y3>(?:19|20)\d{{2}}))")


_RANGE = re.compile(
    rf"\b{_date_pat('s')}\s*(?:-|\u2013|\u2014|\u2010|\u2212|to|until)\s*"
    rf"(?:{_date_pat('e')}|(?P<now>present|current|now|ongoing|today|till date))",
    re.I,
)


def _point(m: re.Match, p: str) -> tuple[int, int, bool]:
    """(year, month, month_was_explicit) for one side of a range."""
    g = m.groupdict()
    if g[f"{p}mon"]:
        return int(g[f"{p}y1"]), _MONTHS[g[f"{p}mon"][:3].lower()], True
    if g[f"{p}num"] and 1 <= int(g[f"{p}num"]) <= 12:
        return int(g[f"{p}y2"]), int(g[f"{p}num"]), True
    year = g[f"{p}y3"] or g[f"{p}y2"] or g[f"{p}y1"]
    return int(year), 6, False  # year only: assume mid-year


def _label(year: int, month: int, explicit: bool) -> str:
    if not explicit:
        return str(year)
    return f"{list(_MONTHS)[month - 1].title()} {year}"


@dataclass
class Role:
    header: str
    title: str
    company: str
    start: str
    end: str
    months: int
    highlights: list[str] = field(default_factory=list)
    span: tuple[int, int] = field(default=(0, 0), repr=False)  # month indexes, end exclusive


_TITLE_WORDS = re.compile(
    r"\b(engineer|developer|manager|analyst|designer|scientist|consultant|intern|lead|"
    r"director|architect|administrator|specialist|coordinator|associate|officer|president|"
    r"head|owner|founder|technician|programmer|tester|qa|devops|sre|accountant|nurse|"
    r"teacher|assistant|representative|executive|supervisor|recruiter|researcher|"
    r"strategist|producer|writer|editor|marketer|advisor|agent)\b", re.I)
_BULLET = re.compile(r"^[\u2022\u00b7\u25cf\u25aa\u25e6\-*\u2013>]+\s*")


def _looks_like_bullet(line: str) -> bool:
    return bool(_BULLET.match(line)) or len(line) > 85 or line.endswith(".")


def _split_header(header: str) -> tuple[str, str]:
    parts = [p.strip() for p in re.split(r"\s+(?:at|@)\s+|\s*[|\u2014\u2013]\s*|\s+-\s+|,\s+|\s{2,}", header)
             if p.strip()]
    title = next((p for p in parts if _TITLE_WORDS.search(p)), "")
    company = ", ".join(p for p in parts if p != title)
    return title, company


def parse_roles(section: str, today: date | None = None) -> list[Role]:
    today = today or date.today()
    now_idx = today.year * 12 + today.month - 1
    lines = [ln for ln in section.split("\n") if ln.strip()]

    roles: list[Role] = []
    first_lines: list[int] = []  # line where each role's header begins
    date_lines: list[int] = []   # line holding each role's date range
    for i, line in enumerate(lines):
        m = _RANGE.search(line)
        if not m:
            continue
        sy, sm, s_explicit = _point(m, "s")
        if m.group("now"):
            ey, em, e_explicit = today.year, today.month, True
            end_label = "Present"
        else:
            ey, em, e_explicit = _point(m, "e")
            end_label = _label(ey, em, e_explicit)
        start_idx, end_idx = sy * 12 + sm - 1, min(ey * 12 + em - 1, now_idx)
        if sy < 1970 or start_idx > now_idx or end_idx < start_idx:
            continue
        # "Jan 2020 - Dec 2020" is 12 months; "2020 - 2021" is 12 months too.
        span_end = end_idx + (1 if s_explicit and e_explicit else 0)

        header = (line[:m.start()] + " " + line[m.end():]).strip(" ,|-\u2013\u2014\u2022()@\t")
        first = i
        if i > 0 and not _RANGE.search(lines[i - 1]) and not _looks_like_bullet(lines[i - 1]):
            prev = lines[i - 1].strip()
            header = f"{prev} \u2014 {header}" if header else prev
            first = i - 1
        title, company = _split_header(header)
        roles.append(Role(header=header, title=title, company=company,
                          start=_label(sy, sm, s_explicit), end=end_label,
                          months=span_end - start_idx, span=(start_idx, span_end)))
        first_lines.append(first)
        date_lines.append(i)

    # the lines between one role's header and the next become its highlights
    for n, role in enumerate(roles):
        stop = first_lines[n + 1] if n + 1 < len(roles) else len(lines)
        for ln in lines[date_lines[n] + 1:stop]:
            text = _BULLET.sub("", ln).strip()
            if len(text) >= 15 and len(role.highlights) < 3:
                role.highlights.append(text[:170] + ("\u2026" if len(text) > 170 else ""))
    return roles


def total_months(roles: list[Role]) -> int:
    """Months of experience, with overlapping roles counted once."""
    total, cur_s, cur_e = 0, None, None
    for s, e in sorted(r.span for r in roles):
        if cur_e is None or s > cur_e:
            if cur_e is not None:
                total += cur_e - cur_s
            cur_s, cur_e = s, e
        else:
            cur_e = max(cur_e, e)
    if cur_e is not None:
        total += cur_e - cur_s
    return total


_STATED_YEARS = re.compile(
    r"(\d{1,2})\+?\s*(?:years?|yrs?)(?:\s+of)?\s+(?:[\w/&-]+\s+){0,3}?experience", re.I)


# --------------------------------------------------------------------------- #
# Contact, education
# --------------------------------------------------------------------------- #

_EMAIL = re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+")
_NOT_A_NAME = re.compile(r"resume|curriculum|vitae|\bcv\b|@|\d", re.I)
_NAME = re.compile(r"[A-Za-z][A-Za-z.'\u2019-]*(?: [A-Za-z][A-Za-z.'\u2019-]*){1,3}")

_DEGREES = [
    ("PhD", re.compile(r"\bph\.?\s?d\b|\bdoctorate\b|\bdoctor of philosophy\b", re.I)),
    ("Master's", re.compile(r"\bmaster(?:['\u2019]?s)?\b|\bm\.?sc\b|\bmba\b|\bm\.eng\b|\bm\.s\.", re.I)),
    ("Bachelor's", re.compile(
        r"\bbachelor(?:['\u2019]?s)?\b|\bb\.?sc\b|\bb\.a\.|\bb\.s\.|\bb\.eng\b|\bb\.?tech\b", re.I)),
    ("Associate", re.compile(r"\bassociate(?:['\u2019]?s)? (?:degree|of)\b|\ba\.a\.s?\b", re.I)),
]


def guess_name(text: str, filename: str) -> str:
    for line in text.split("\n")[:6]:
        line = line.strip()
        if (_NAME.fullmatch(line) and not _NOT_A_NAME.search(line)
                and not _TITLE_WORDS.search(line) and not _heading_key(line)):
            return line.title() if line.isupper() else line
    stem = re.sub(r"\.pdf$", "", filename, flags=re.I)
    return re.sub(r"[_\-]+", " ", stem).strip().title() or "Unnamed candidate"


def highest_degree(text: str) -> str | None:
    for label, pattern in _DEGREES:
        if pattern.search(text):
            return label
    return None


# --------------------------------------------------------------------------- #
# Public entry point
# --------------------------------------------------------------------------- #

@dataclass
class Resume:
    filename: str
    name: str
    email: str | None
    education: str | None
    roles: list[Role]
    years: float
    years_source: str            # "dates" (from date ranges), "stated", or "none"
    skills: dict[str, str]       # skill -> category
    skills_outside: set[str]     # skills also seen outside the Skills section
    text: str = field(repr=False, default="")
    flat: str = field(repr=False, default="")
    flat_outside: str = field(repr=False, default="")


def parse_resume(data: bytes, filename: str, today: date | None = None) -> Resume:
    text = extract_text(data)
    sections = split_sections(text)

    outside = "\n".join(v for k, v in sections.items() if k != "skills")
    skills = find_skills(text)
    skills_outside = find_skills(outside) & skills

    history = sections.get("experience") or "\n".join(
        v for k, v in sections.items() if k not in ("education", "skills", "other"))
    roles = parse_roles(history, today)
    months = total_months(roles)

    if months:
        years, source = round(months / 12, 1), "dates"
    else:
        stated = [int(n) for n in _STATED_YEARS.findall(text)]
        years, source = (float(max(stated)), "stated") if stated else (0.0, "none")

    email = _EMAIL.search(text)
    return Resume(
        filename=filename,
        name=guess_name(text, filename),
        email=email.group(0) if email else None,
        education=highest_degree(sections.get("education") or text),
        roles=roles,
        years=years,
        years_source=source,
        skills={s: SKILL_CATEGORY[s] for s in sorted(skills)},
        skills_outside=skills_outside,
        text=text,
        flat=flatten(text),
        flat_outside=flatten(outside),
    )
