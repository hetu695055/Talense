from __future__ import annotations

import json
import os
import re
import uuid

import httpx

from backend.schemas import Criterion, CriterionTier, RoleCriteria

TECH_KEYWORDS = [
    "React", "TypeScript", "JavaScript", "Python", "FastAPI", "Django", "Flask", "Node.js", "Express", "NestJS",
    "PostgreSQL", "SQL", "MySQL", "Docker", "CI/CD", "AWS", "GCP", "Pytest", "Jest", "Vitest", "Playwright",
    "Pandas", "NumPy", "Power BI", "Tableau", "Metabase", "Streamlit", "dbt", "A/B Testing", "Mixpanel",
    "Amplitude", "LLM", "REST API", "Unit Testing", "Integration Testing",
]


def _extract_keywords(text: str) -> list[str]:
    found = [kw for kw in TECH_KEYWORDS if re.search(rf"(?<!\w){re.escape(kw)}(?!\w)", text, re.IGNORECASE)]
    if found:
        return found
    words = re.findall(r"[A-Za-z][A-Za-z0-9.+#/-]{2,}", text)
    stop = {"with", "and", "the", "for", "from", "that", "this", "have", "experience", "strong", "solid", "years"}
    dedup: list[str] = []
    for w in words:
        wl = w.lower()
        if wl not in stop and wl not in [d.lower() for d in dedup]:
            dedup.append(w)
        if len(dedup) >= 6:
            break
    return dedup


def _deterministic_parse_jd(jd_text: str, role_id: str | None = None) -> RoleCriteria:
    lines = [ln.strip() for ln in jd_text.splitlines() if ln.strip()]
    title = "Software Engineer"
    location = "Bengaluru / Hybrid"
    exp_level = "1-4 years"

    for ln in lines[:6]:
        m_role = re.match(r"^(?:role|title|position)\s*[:\-]\s*(.+)$", ln, re.IGNORECASE)
        if m_role:
            title = m_role.group(1).strip()
        m_loc = re.search(r"location\s*[:\-]\s*([^|]+)", ln, re.IGNORECASE)
        if m_loc:
            location = m_loc.group(1).strip()
        m_exp = re.search(r"experience\s*[:\-]\s*([^|]+)", ln, re.IGNORECASE)
        if m_exp:
            exp_level = m_exp.group(1).strip()

    if title == "Software Engineer" and lines:
        first = lines[0]
        if len(first) < 80 and ":" not in first:
            title = first

    current_tier: CriterionTier = "must_have"
    criteria: list[Criterion] = []
    idx = 1

    for ln in lines:
        low = ln.lower()
        if "must-have" in low or "must have" in low or "required" in low:
            current_tier = "must_have"
            continue
        if "nice-to-have" in low or "nice to have" in low or "preferred" in low or "bonus" in low:
            current_tier = "nice_to_have"
            continue
        if "deal-breaker" in low or "deal breaker" in low or "disqualifier" in low:
            current_tier = "deal_breaker"
            continue

        if ln.startswith("-") or ln.startswith("*") or re.match(r"^\d+\.", ln):
            clean = re.sub(r"^[-*\d.\s]+", "", ln).strip()
            if len(clean) < 8:
                continue
            weight = 2.0 if current_tier == "must_have" else (1.0 if current_tier == "nice_to_have" else 3.0)
            criteria.append(
                Criterion(
                    id=f"c-{idx}",
                    name=clean[:120],
                    tier=current_tier,
                    weight=weight,
                    keywords=_extract_keywords(clean),
                )
            )
            idx += 1

    if not criteria:
        kws = _extract_keywords(jd_text)
        criteria = [
            Criterion(id="c-1", name="Core Technical Stack", tier="must_have", weight=2.0, keywords=kws[:4]),
            Criterion(id="c-2", name="Backend & Data Systems", tier="must_have", weight=2.0, keywords=kws[2:6] or kws),
            Criterion(id="c-3", name="Production Delivery & Testing", tier="nice_to_have", weight=1.0, keywords=["Testing", "Docker", "CI/CD"]),
        ]

    return RoleCriteria(
        role_id=role_id or f"role-{uuid.uuid4().hex[:8]}",
        title=title,
        location=location,
        experience_level=exp_level,
        jd_text=jd_text,
        criteria=criteria,
    )


async def parse_jd_to_criteria(jd_text: str, role_id: str | None = None) -> RoleCriteria:
    """Extract structured must-have, nice-to-have, and deal-breaker criteria from a JD."""
    gemini_key = os.getenv("GEMINI_API_KEY", "").strip()
    if gemini_key:
        try:
            prompt = (
                "Extract structured hiring criteria from this Job Description as strict JSON with keys: "
                "title, location, experience_level, criteria (list of {name, tier: must_have|nice_to_have|deal_breaker, "
                "weight: 0.5-3.0, keywords: list[str]}).\n\nJD:\n" + jd_text[:6000]
            )
            url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.0-flash:generateContent?key={gemini_key}"
            async with httpx.AsyncClient(timeout=15.0) as client:
                resp = await client.post(
                    url,
                    json={
                        "contents": [{"parts": [{"text": prompt}]}],
                        "generationConfig": {"responseMimeType": "application/json"},
                    },
                )
                if resp.status_code == 200:
                    data = resp.json()
                    raw = data["candidates"][0]["content"]["parts"][0]["text"]
                    parsed = json.loads(raw)
                    crits = [
                        Criterion(
                            id=f"c-{i+1}",
                            name=c["name"][:120],
                            tier=c.get("tier", "must_have"),
                            weight=float(c.get("weight", 1.5)),
                            keywords=c.get("keywords", []),
                        )
                        for i, c in enumerate(parsed.get("criteria", []))
                    ]
                    if crits:
                        return RoleCriteria(
                            role_id=role_id or f"role-{uuid.uuid4().hex[:8]}",
                            title=parsed.get("title", "Software Engineer"),
                            location=parsed.get("location", "Bengaluru / Hybrid"),
                            experience_level=parsed.get("experience_level", "1-4 years"),
                            jd_text=jd_text,
                            criteria=crits,
                        )
        except Exception:
            pass

    return _deterministic_parse_jd(jd_text, role_id=role_id)
