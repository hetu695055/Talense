from __future__ import annotations

import asyncio
import hashlib
import re
from typing import Literal

import numpy as np
from rapidfuzz import fuzz
from sklearn.feature_extraction.text import TfidfVectorizer

from backend.schemas import CandidateScore, ConfidenceLevel, Criterion, CriterionScore, FitBand, Resume, RoleCriteria

_SCORE_CACHE: dict[str, CandidateScore] = {}

TRANSFERABLE_SIGNALS = [
    (r"\b(architected|designed|built|owned|shipped|delivered|migrated|scaled|bootstrapped)\b", 12),
    (r"\b(\d+%|\d+x|\d+k|\d+m|\d+ms|\d+\+)\b", 16),
    (r"\b(test|pytest|jest|vitest|playwright|junit|tdd|coverage|automated)\b", 14),
    (r"\b(schema|database|sql|postgres|mysql|sqlite|duckdb|relational|index)\b", 12),
    (r"\b(api|rest|graphql|microservice|backend|server|webhook)\b", 12),
    (r"\b(ui|frontend|component|dashboard|vue|angular|svelte|preact|react|htmx)\b", 12),
    (r"\b(docker|ci/cd|kubernetes|aws|gcp|linux|deploy)\b", 10),
    (r"\b(open-source|github|saas|0-to-1|founding|sole engineer)\b", 12),
]

FLUFF_PATTERNS = [
    r"\b(coordinated|attended|standups|status reports|slide decks|jira boards|no direct coding)\b",
    r"\b(followed online tutorials|spearheaded synergy|ninja)\b",
]


def verify_quote(quote: str, raw_text: str) -> tuple[bool, Literal["exact", "fuzzy", "none"], str]:
    """Verify an evidence quote against the resume raw_text in code.

    Drops unverified quotes and returns (verified, match_type, cleaned_quote).
    """
    q = (quote or "").strip()
    if len(q) < 6 or not raw_text:
        return False, "none", ""

    if q.lower() in raw_text.lower():
        return True, "exact", q

    best_score = 0.0
    best_line = ""
    for line in raw_text.splitlines():
        ln = line.strip()
        if len(ln) < 6:
            continue
        ratio = fuzz.partial_ratio(q.lower(), ln.lower())
        if ratio > best_score:
            best_score = ratio
            best_line = ln

    if best_score >= 82:
        return True, "fuzzy", q if len(q) <= len(best_line) else best_line[:160]

    return False, "none", ""


def compute_embedding_first_pass(resumes: list[Resume], jd_text: str) -> dict[str, float]:
    """Compute TF-IDF + numpy cosine similarity scores (0-100) for all resumes."""
    if not resumes:
        return {}
    corpus = [jd_text] + [r.raw_text for r in resumes]
    vectorizer = TfidfVectorizer(stop_words="english", ngram_range=(1, 2), max_features=3000)
    matrix = vectorizer.fit_transform(corpus).toarray()
    jd_vec = matrix[0]
    jd_norm = np.linalg.norm(jd_vec) or 1e-9

    scores: dict[str, float] = {}
    for idx, res in enumerate(resumes):
        vec = matrix[idx + 1]
        denom = (np.linalg.norm(vec) * jd_norm) or 1e-9
        sim = float(np.dot(vec, jd_vec) / denom)
        scores[res.id] = round(min(100.0, max(0.0, sim * 180.0)), 1)
    return scores


def _compute_transferable_score(resume: Resume) -> float:
    text = resume.raw_text.lower()
    score = 22.0
    for pattern, pts in TRANSFERABLE_SIGNALS:
        if re.search(pattern, text, re.IGNORECASE):
            score += pts
    for fluff in FLUFF_PATTERNS:
        if re.search(fluff, text, re.IGNORECASE):
            score -= 22.0
    if len(resume.experience) >= 1 and any(len(e.summary) > 40 for e in resume.experience):
        score += 8.0
    return round(min(100.0, max(5.0, score)), 1)


def _find_best_evidence_line(resume: Resume, keywords: list[str], criterion_name: str) -> tuple[str, list[str]]:
    lines = [ln.strip("- ").strip() for ln in resume.raw_text.splitlines() if ln.strip()]
    kws = keywords or [w for w in re.findall(r"[A-Za-z0-9.+#]+", criterion_name) if len(w) > 3]
    best_line = ""
    best_hits: list[str] = []

    for ln in lines:
        if ln.startswith("Location:") or ln.startswith("Email:") or ln == resume.name:
            continue
        hits = [kw for kw in kws if re.search(rf"(?<!\w){re.escape(kw)}(?!\w)", ln, re.IGNORECASE)]
        if len(hits) > len(best_hits):
            best_hits = hits
            best_line = ln

    return best_line[:180], best_hits


def _score_deal_breaker(criterion: Criterion, resume: Resume) -> CriterionScore:
    low_name = criterion.name.lower()
    text = resume.raw_text.lower()

    if "notice period" in low_name or "90 days" in low_name:
        np_match = re.search(r"(\d+)\s*days", resume.notice_period.lower())
        days = int(np_match.group(1)) if np_match else 0
        if days > 90 and "buyout" not in resume.notice_period.lower():
            quote = f"Notice Period: {resume.notice_period}"
            verified, mtype, clean_q = verify_quote(quote, resume.raw_text)
            return CriterionScore(
                criterion_id=criterion.id,
                name=criterion.name,
                tier=criterion.tier,
                score=10.0,
                weight=criterion.weight,
                evidence_quote=clean_q,
                quote_verified=verified,
                match_type=mtype,
                missing="Notice period exceeds 90 days without buyout option",
                confidence="High" if verified else "Low",
            )
        quote = f"Notice Period: {resume.notice_period}"
        verified, mtype, clean_q = verify_quote(quote, resume.raw_text)
        return CriterionScore(
            criterion_id=criterion.id,
            name=criterion.name,
            tier=criterion.tier,
            score=95.0,
            weight=criterion.weight,
            evidence_quote=clean_q,
            quote_verified=verified,
            match_type=mtype,
            missing="",
            confidence="High" if verified else "Medium",
        )

    if "no hands-on" in low_name or "shipped" in low_name or "sql queries" in low_name:
        has_fluff = any(re.search(p, text, re.IGNORECASE) for p in FLUFF_PATTERNS)
        has_build = bool(re.search(r"\b(built|developed|shipped|architected|designed|wrote|implemented|owned)\b", text))
        if has_fluff and not has_build:
            line, _ = _find_best_evidence_line(resume, ["coordinated", "reports", "tutorials", "no direct"], criterion.name)
            verified, mtype, clean_q = verify_quote(line, resume.raw_text)
            return CriterionScore(
                criterion_id=criterion.id,
                name=criterion.name,
                tier=criterion.tier,
                score=15.0,
                weight=criterion.weight,
                evidence_quote=clean_q,
                quote_verified=verified,
                match_type=mtype,
                missing="Lacks verified hands-on shipped implementation proof",
                confidence="High" if verified else "Low",
            )

    best_line, _ = _find_best_evidence_line(resume, criterion.keywords, criterion.name)
    verified, mtype, clean_q = verify_quote(best_line, resume.raw_text)
    return CriterionScore(
        criterion_id=criterion.id,
        name=criterion.name,
        tier=criterion.tier,
        score=90.0,
        weight=criterion.weight,
        evidence_quote=clean_q,
        quote_verified=verified,
        match_type=mtype,
        missing="",
        confidence="High" if verified else "Medium",
    )


def _score_single_resume_sync(resume: Resume, role: RoleCriteria, emb_score: float) -> CandidateScore:
    cache_key = hashlib.sha256(
        f"{resume.id}:{resume.raw_text}:{role.model_dump_json()}".encode("utf-8")
    ).hexdigest()
    if cache_key in _SCORE_CACHE:
        return _SCORE_CACHE[cache_key].model_copy(deep=True)

    crit_scores: list[CriterionScore] = []
    weighted_sum = 0.0
    total_weight = 0.0
    deal_breaker_penalty = 0.0

    has_fluff = any(re.search(p, resume.raw_text, re.IGNORECASE) for p in FLUFF_PATTERNS)

    for crit in role.criteria:
        if crit.tier == "deal_breaker":
            cs = _score_deal_breaker(crit, resume)
            crit_scores.append(cs)
            if cs.score < 40:
                deal_breaker_penalty += 25.0
            continue

        kws = crit.keywords or [w for w in re.findall(r"[A-Za-z0-9.+#]+", crit.name) if len(w) > 3]
        best_line, hits = _find_best_evidence_line(resume, kws, crit.name)
        all_hits = [kw for kw in kws if re.search(rf"(?<!\w){re.escape(kw)}(?!\w)", resume.raw_text, re.IGNORECASE)]
        missing_kws = [kw for kw in kws if kw not in all_hits]

        ratio = len(all_hits) / max(1, len(kws))
        raw_score = 25.0 + ratio * 70.0
        if has_fluff and best_line and any(re.search(p, best_line, re.IGNORECASE) for p in FLUFF_PATTERNS):
            raw_score = min(raw_score, 32.0)

        verified, mtype, clean_q = verify_quote(best_line, resume.raw_text)
        conf: ConfidenceLevel = "High" if (verified and len(all_hits) >= 2) else ("Medium" if verified else "Low")
        if not verified:
            clean_q = ""
            conf = "Low"
            raw_score = min(raw_score, 55.0)

        cs = CriterionScore(
            criterion_id=crit.id,
            name=crit.name,
            tier=crit.tier,
            score=round(min(100.0, max(0.0, raw_score)), 1),
            weight=crit.weight,
            evidence_quote=clean_q,
            quote_verified=verified,
            match_type=mtype,
            missing=", ".join(missing_kws[:4]) if missing_kws else "",
            confidence=conf,
        )
        crit_scores.append(cs)
        weighted_sum += cs.score * crit.weight
        total_weight += crit.weight

    base_total = (weighted_sum / total_weight) if total_weight > 0 else emb_score
    total = round(max(0.0, min(100.0, base_total - deal_breaker_penalty)), 1)

    fit_band: FitBand = "Strong" if total >= 75.0 else ("Good" if total >= 55.0 else "Developing")
    transferable = _compute_transferable_score(resume)

    top_reasons = [
        f"{cs.name[:48]} ({cs.score:.0f}/100)"
        for cs in sorted(crit_scores, key=lambda x: x.score, reverse=True)[:3]
    ]

    result = CandidateScore(
        resume_id=resume.id,
        candidate_name=resume.name,
        fit_band=fit_band,
        total=total,
        embedding_score=emb_score,
        transferable_score=transferable,
        criteria=crit_scores,
        badges=[],
        top_reasons=top_reasons,
    )
    _SCORE_CACHE[cache_key] = result.model_copy(deep=True)
    return result


async def score_resumes_pipeline(
    resumes: list[Resume],
    role: RoleCriteria,
    top_n: int = 30,
) -> list[CandidateScore]:
    """Run embedding first pass, then concurrent cached criterion scoring with quote verification."""
    if not resumes:
        return []

    emb_scores = compute_embedding_first_pass(resumes, role.jd_text)
    sorted_resumes = sorted(resumes, key=lambda r: emb_scores.get(r.id, 0.0), reverse=True)
    top_resumes = sorted_resumes[:top_n]
    tail_resumes = sorted_resumes[top_n:]

    sem = asyncio.Semaphore(8)

    async def _worker(res: Resume) -> CandidateScore:
        async with sem:
            return await asyncio.to_thread(_score_single_resume_sync, res, role, emb_scores.get(res.id, 0.0))

    scored_top = await asyncio.gather(*[_worker(r) for r in top_resumes])
    scored_tail = [
        _score_single_resume_sync(r, role, emb_scores.get(r.id, 0.0))
        for r in tail_resumes
    ]

    combined = list(scored_top) + scored_tail
    return sorted(combined, key=lambda s: s.total, reverse=True)
