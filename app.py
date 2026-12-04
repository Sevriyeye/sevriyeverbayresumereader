"""Resume Screener: upload PDF resumes, score them against a job description.

Run:  python app.py   then open http://127.0.0.1:5000
Files are read in memory and never written to disk.
"""
from __future__ import annotations

import os
from pathlib import Path

from flask import Flask, render_template, request

from resume_parser import ResumeError, parse_resume
from scorer import analyze_job, score_all, split_keywords

MAX_FILES = 20
MAX_UPLOAD_MB = 100
MIN_JOB_CHARS = 40

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = MAX_UPLOAD_MB * 1024 * 1024

SAMPLES = Path(__file__).with_name("samples")


def _sample_jobs() -> list[tuple[str, str]]:
    """(title, text) for each sample job description found in samples/."""
    files = [SAMPLES / "job_description.txt", *sorted((SAMPLES / "jobs").glob("*.txt"))]
    jobs = []
    for f in files:
        try:
            text = f.read_text().strip()
        except OSError:
            continue
        title = next((ln.strip() for ln in text.splitlines() if ln.strip()), f.stem)
        jobs.append((title, text))
    return jobs


def _form_page(errors: list[str], status: int = 400, keep_form: bool = True):
    # keep_form=False is for oversized uploads: reading the form again would fail the same way
    form = request.form if keep_form else {}
    return render_template(
        "index.html",
        errors=errors,
        job_description=form.get("job_description", ""),
        keywords=form.get("keywords", ""),
        sample_jobs=_sample_jobs(),
        max_files=MAX_FILES,
    ), status


@app.get("/")
def index():
    return render_template("index.html", errors=[], job_description="", keywords="",
                           sample_jobs=_sample_jobs(), max_files=MAX_FILES)


@app.post("/analyze")
def analyze():
    job_text = request.form.get("job_description", "").strip()
    files = [f for f in request.files.getlist("resumes") if f and f.filename]

    errors = []
    if len(job_text) < MIN_JOB_CHARS:
        errors.append("Paste the full job description (at least a few sentences).")
    if not files:
        errors.append("Choose at least one PDF resume.")
    if len(files) > MAX_FILES:
        errors.append(f"Upload {MAX_FILES} resumes or fewer at a time.")
    if errors:
        return _form_page(errors)

    resumes, failed = [], []
    for f in files:
        name = os.path.basename(f.filename)
        data = f.read()
        if b"%PDF" not in data[:1024]:
            failed.append((name, "This is not a PDF file."))
            continue
        try:
            resumes.append(parse_resume(data, name))
        except ResumeError as exc:
            failed.append((name, str(exc)))

    if not resumes:
        return _form_page(["None of the files could be read."] +
                          [f"{n}: {why}" for n, why in failed])

    job = analyze_job(job_text, split_keywords(request.form.get("keywords", "")))
    results = score_all(job, resumes)
    return render_template("results.html", job=job, results=results, failed=failed)


@app.errorhandler(413)
def too_large(_):
    return _form_page([f"Upload is larger than {MAX_UPLOAD_MB} MB. Send fewer or smaller files, "
                       "then paste the job description again."], 413, keep_form=False)


if __name__ == "__main__":
    app.run(host=os.environ.get("HOST", "127.0.0.1"), port=int(os.environ.get("PORT", 5000)))
