from __future__ import annotations

import io
import re
import uuid
import xml.etree.ElementTree as ET
import zipfile
from pathlib import Path

import pdfplumber

from backend.schemas import ExperienceItem, Resume

COMMON_SKILLS = [
    "React", "TypeScript", "JavaScript", "Vue", "Angular", "Svelte", "Next.js", "HTML", "CSS", "Tailwind",
    "Python", "FastAPI", "Django", "Flask", "Node.js", "Express", "NestJS", "Go", "Java", "Spring Boot", "Rust",
    "PostgreSQL", "MySQL", "SQLite", "SQL", "MongoDB", "Redis", "DuckDB", "Oracle",
    "Docker", "Kubernetes", "AWS", "GCP", "CI/CD", "GitHub Actions", "Git", "Linux",
    "Pytest", "Jest", "Vitest", "Playwright", "JUnit", "TDD", "Unit Testing",
    "Pandas", "NumPy", "Power BI", "Tableau", "Metabase", "Streamlit", "dbt", "A/B Testing", "Mixpanel", "Amplitude",
    "LLM", "REST API", "GraphQL", "WebSockets",
]

INDIAN_CITIES = [
    "Bengaluru", "Bangalore", "Mumbai", "Pune", "Hyderabad", "Chennai", "Delhi", "Gurugram", "Noida",
    "Kolkata", "Ahmedabad", "Jaipur", "Kochi", "Lucknow", "Indore", "Chandigarh", "Remote",
]


def _extract_pdf_text(content: bytes) -> str:
    text_parts: list[str] = []
    with pdfplumber.open(io.BytesIO(content)) as pdf:
        for page in pdf.pages:
            t = page.extract_text() or ""
            if t.strip():
                text_parts.append(t)
    return "\n".join(text_parts).strip()


def _extract_docx_text(content: bytes) -> str:
    with zipfile.ZipFile(io.BytesIO(content)) as zf:
        if "word/document.xml" not in zf.namelist():
            return ""
        xml_bytes = zf.read("word/document.xml")
    root = ET.fromstring(xml_bytes)
    paragraphs: list[str] = []
    for p in root.iter():
        if p.tag.endswith("}p"):
            texts = [t.text for t in p.iter() if t.tag.endswith("}t") and t.text]
            if texts:
                paragraphs.append("".join(texts))
    return "\n".join(paragraphs).strip()


def extract_india_fields(raw_text: str) -> dict:
    notice_match = re.search(
        r"(?:notice\s*period|np)\s*[:\-]\s*([^\n|;]+)",
        raw_text,
        re.IGNORECASE,
    )
    if notice_match:
        notice_period = notice_match.group(1).strip()
    elif re.search(r"\bimmediate\s+joiner\b|\bimmediately\s+available\b", raw_text, re.IGNORECASE):
        notice_period = "Immediate"
    else:
        notice_period = "Not specified"

    ctc_match = re.search(
        r"(?:current\s*ctc|expected\s*ctc|ctc|salary)\s*[:\-]\s*([^\n|;]+)",
        raw_text,
        re.IGNORECASE,
    )
    if ctc_match:
        ctc = ctc_match.group(1).strip()
    else:
        lpa_match = re.search(r"\b\d+(?:\.\d+)?\s*LPA\b", raw_text, re.IGNORECASE)
        ctc = lpa_match.group(0) if lpa_match else "Not specified"

    loc_match = re.search(r"(?:location|city|based\s+in)\s*[:\-]\s*([^\n|;]+)", raw_text, re.IGNORECASE)
    if loc_match:
        location = loc_match.group(1).strip()
    else:
        found_city = next((c for c in INDIAN_CITIES if re.search(rf"\b{re.escape(c)}\b", raw_text, re.IGNORECASE)), None)
        location = found_city or "Not specified"

    is_fresher = bool(
        re.search(r"\bfresher\b|\b0\s*years?\b|\b202[456]\s+graduate\b|\bstatus\s*:\s*fresher\b", raw_text, re.IGNORECASE)
    )
    if re.search(r"\bstatus\s*:\s*experienced\b", raw_text, re.IGNORECASE):
        is_fresher = False

    return {
        "notice_period": notice_period,
        "ctc": ctc,
        "location": location,
        "is_fresher": is_fresher,
    }


def parse_resume_text(raw_text: str, filename: str = "resume.txt", is_synthetic: bool = False) -> Resume:
    lines = [ln.strip() for ln in raw_text.splitlines() if ln.strip()]
    fallback_name = Path(filename).stem.replace("_", " ").replace("-", " ").title()
    name = lines[0][:60] if lines and len(lines[0]) < 60 and "@" not in lines[0] else fallback_name

    email_match = re.search(r"[\w.+-]+@[\w-]+\.[\w.-]+", raw_text)
    email = email_match.group(0) if email_match else ""

    skills = [s for s in COMMON_SKILLS if re.search(rf"(?<!\w){re.escape(s)}(?!\w)", raw_text, re.IGNORECASE)]

    exp_items: list[ExperienceItem] = []
    for ln in lines:
        m = re.match(r"^-?\s*(.+?)\s+at\s+(.+?)\s*\(([^-]+?)\s*-\s*([^)]+?)\)\s*:\s*(.+)$", ln)
        if m:
            exp_items.append(
                ExperienceItem(
                    title=m.group(1).strip(),
                    company=m.group(2).strip(),
                    start=m.group(3).strip(),
                    end=m.group(4).strip(),
                    summary=m.group(5).strip(),
                )
            )

    projects: list[str] = []
    in_projects = False
    for ln in lines:
        if re.match(r"^projects?\s*:", ln, re.IGNORECASE):
            in_projects = True
            continue
        if in_projects:
            if re.match(r"^(experience|education|skills)\s*:", ln, re.IGNORECASE):
                in_projects = False
            elif ln.startswith("-") or len(ln) > 10:
                projects.append(ln.lstrip("- ").strip())

    india = extract_india_fields(raw_text)

    return Resume(
        id=f"res-{uuid.uuid4().hex[:8]}",
        name=name,
        email=email,
        skills=skills,
        experience=exp_items,
        projects=projects,
        notice_period=india["notice_period"],
        ctc=india["ctc"],
        location=india["location"],
        is_fresher=india["is_fresher"],
        raw_text=raw_text,
        is_synthetic=is_synthetic,
    )


def ingest_file(filename: str, content: bytes, is_synthetic: bool = False) -> list[Resume]:
    ext = Path(filename).suffix.lower()
    if ext == ".zip":
        results: list[Resume] = []
        with zipfile.ZipFile(io.BytesIO(content)) as zf:
            for info in zf.infolist():
                if info.is_dir() or Path(info.filename).name.startswith("."):
                    continue
                inner_ext = Path(info.filename).suffix.lower()
                if inner_ext in {".pdf", ".docx", ".txt", ".md"}:
                    results.extend(ingest_file(info.filename, zf.read(info.filename), is_synthetic=is_synthetic))
        return results

    if ext == ".pdf":
        text = _extract_pdf_text(content)
    elif ext == ".docx":
        text = _extract_docx_text(content)
    else:
        text = content.decode("utf-8", errors="ignore")

    if not text.strip():
        text = f"Empty or scanned resume: {filename}"
    return [parse_resume_text(text, filename=filename, is_synthetic=is_synthetic)]
