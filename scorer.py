"""Score resumes against a job description.

Final score (0-100) blends three signals:

  skills      60%   required skills count fully, preferred skills count half
  similarity  25%   TF-IDF cosine similarity between resume and job text
  experience  15%   candidate years vs the years the job asks for

If the job description gives no skills or no years requirement, that signal is
dropped and the remaining weights are rescaled so the score still spans 0-100.
"""
from __future__ import annotations

import math
import re
from collections import Counter
from dataclasses import dataclass, field

from resume_parser import Resume
from skills import SKILL_CATEGORY, canonical_name, find_skills, has_keyword

WEIGHTS = {"skills": 0.60, "similarity": 0.25, "experience": 0.15}
LISTED_ONLY_CREDIT = 0.7   # skill appears only in the Skills list, never in a job or project
PREFERRED_WEIGHT = 0.5
SIMILARITY_CEILING = 0.35  # cosine at or above this counts as a full similarity score


# --------------------------------------------------------------------------- #
# Job description
# --------------------------------------------------------------------------- #

@dataclass
class Job:
    text: str
    required: list[str] = field(default_factory=list)
    preferred: list[str] = field(default_factory=list)
    min_years: float | None = None


_PREFERRED_CUE = re.compile(
    r"nice[- ]to[- ]have|preferred|bonus|desirable|good to have|\ba plus\b|\bplus\b|optional", re.I)
_REQUIRED_HEADING = re.compile(
    r"requirements?|qualifications?|must[- ]have|required|responsibilit|what you.ll|about you", re.I)
_YEARS = re.compile(r"(\d{1,2})\s*\+?\s*(?:years?|yrs?)", re.I)


def split_keywords(raw: str) -> list[str]:
    return [k.strip() for k in re.split(r"[,\n;]", raw or "") if k.strip()][:20]


def analyze_job(text: str, extra_keywords: list[str] | None = None) -> Job:
    required: dict[str, None] = {}
    preferred: dict[str, None] = {}
    preferred_mode = False

    for line in text.split("\n"):
        stripped = line.strip()
        if not stripped:
            continue
        is_heading = len(stripped) <= 60 and not stripped.endswith(".")
        if is_heading and _PREFERRED_CUE.search(stripped):
            preferred_mode = True
        elif is_heading and _REQUIRED_HEADING.search(stripped):
            preferred_mode = False
        bucket = preferred if (preferred_mode or _PREFERRED_CUE.search(stripped)) else required
        for skill in sorted(find_skills(stripped)):
            bucket[skill] = None

    for kw in extra_keywords or []:
        required[canonical_name(kw)] = None

    for skill in required:               # required wins if a skill shows up in both
        preferred.pop(skill, None)

    years = []
    for m in _YEARS.finditer(text):
        if "experience" in text[m.end():m.end() + 90].lower() or \
           "experience" in text[max(0, m.start() - 40):m.start()].lower():
            years.append(int(m.group(1)))

    return Job(text=text, required=list(required), preferred=list(preferred),
               min_years=float(max(years)) if years else None)


# --------------------------------------------------------------------------- #
# TF-IDF cosine similarity
# --------------------------------------------------------------------------- #

_STOP = frozenset("""a about above after again all also am an and any are as at be because been
before being below between both but by can could did do does doing down during each few for from
further had has have having he her here hers him his how i if in into is it its itself just me
more most my no nor not now of off on once only or other our out over own same she should so some
such than that the their them then there these they this those through to too under until up us
very was we were what when where which while who whom why will with would you your yours
work working team teams role job company ability strong experience years year including etc
looking join responsibilities requirements qualifications skills""".split())


def tokens(text: str) -> list[str]:
    words = [w for w in re.findall(r"[a-z][a-z0-9+#.]*[a-z0-9+#]|[a-z]", text.lower())
             if w not in _STOP and len(w) > 1]
    return words + [f"{a} {b}" for a, b in zip(words, words[1:])]


def tfidf_vectors(docs: list[str]) -> list[dict[str, float]]:
    counts = [Counter(tokens(d)) for d in docs]
    df = Counter(t for c in counts for t in c)
    n = len(docs)
    vectors = []
    for c in counts:
        vec = {t: (1 + math.log(f)) * (math.log((1 + n) / (1 + df[t])) + 1) for t, f in c.items()}
        norm = math.sqrt(sum(v * v for v in vec.values())) or 1.0
        vectors.append({t: v / norm for t, v in vec.items()})
    return vectors


def cosine(a: dict[str, float], b: dict[str, float]) -> float:
    if len(a) > len(b):
        a, b = b, a
    return sum(v * b.get(t, 0.0) for t, v in a.items())


# --------------------------------------------------------------------------- #
# Scoring
# --------------------------------------------------------------------------- #

@dataclass
class Result:
    resume: Resume
    score: int
    band: str
    skills_pct: int | None
    similarity_pct: int
    experience_pct: int | None
    # (skill, state) in job-description order; state is "hit", "listed" (only in the
    # Skills list, so partial credit) or "miss"
    required_items: list[tuple[str, str]]
    preferred_items: list[tuple[str, str]]
    extra_skills: list[str]

    @property
    def required_hits(self) -> int:
        return sum(1 for _, state in self.required_items if state != "miss")

    @property
    def preferred_hits(self) -> int:
        return sum(1 for _, state in self.preferred_items if state != "miss")

    @property
    def has_listed_only(self) -> bool:
        return any(state == "listed" for _, state in self.required_items + self.preferred_items)


def _band(score: int) -> str:
    return "strong" if score >= 75 else "good" if score >= 55 else "partial" if score >= 35 else "weak"


def _credit(resume: Resume, skill: str) -> float:
    if skill in SKILL_CATEGORY:
        if skill in resume.skills_outside:
            return 1.0
        return LISTED_ONLY_CREDIT if skill in resume.skills else 0.0
    # a custom keyword the user typed that isn't in the dictionary
    if has_keyword(resume.flat_outside, skill):
        return 1.0
    return LISTED_ONLY_CREDIT if has_keyword(resume.flat, skill) else 0.0


def score_all(job: Job, resumes: list[Resume]) -> list[Result]:
    vectors = tfidf_vectors([job.text] + [r.text for r in resumes])
    job_vec, resume_vecs = vectors[0], vectors[1:]
    results = []

    for resume, vec in zip(resumes, resume_vecs):
        items: dict[bool, list[tuple[str, str]]] = {True: [], False: []}
        earned = possible = 0.0
        for skills, is_required in ((job.required, True), (job.preferred, False)):
            weight = 1.0 if is_required else PREFERRED_WEIGHT
            for skill in skills:
                credit = _credit(resume, skill)
                possible += weight
                earned += weight * credit
                state = "miss" if credit == 0 else "hit" if credit == 1 else "listed"
                items[is_required].append((skill, state))

        parts: dict[str, float] = {}
        if possible:
            parts["skills"] = earned / possible
        parts["similarity"] = min(1.0, cosine(job_vec, vec) / SIMILARITY_CEILING)
        if job.min_years:
            parts["experience"] = min(1.0, resume.years / job.min_years)

        total_weight = sum(WEIGHTS[k] for k in parts)
        score = round(100 * sum(WEIGHTS[k] * v for k, v in parts.items()) / total_weight)
        wanted = {s for group in items.values() for s, _ in group}

        results.append(Result(
            resume=resume,
            score=score,
            band=_band(score),
            skills_pct=round(parts["skills"] * 100) if "skills" in parts else None,
            similarity_pct=round(parts["similarity"] * 100),
            experience_pct=round(parts["experience"] * 100) if "experience" in parts else None,
            required_items=items[True],
            preferred_items=items[False],
            extra_skills=[s for s in resume.skills if s not in wanted],
        ))

    return sorted(results, key=lambda r: (-r.score, r.resume.name.lower()))
