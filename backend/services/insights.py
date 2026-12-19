from __future__ import annotations

import re
from datetime import datetime
from typing import Optional

import numpy as np

from backend.schemas import (
    BiasAuditResult,
    BiasAuditRow,
    CalibrationSample,
    CandidateScore,
    RedFlag,
    Resume,
    RoleCriteria,
)
from backend.services.scoring import score_resumes_pipeline


def _parse_ym(val: str) -> Optional[int]:
    v = val.strip().lower()
    if v in {"present", "current", "now", "till date"}:
        now = datetime.now()
        return now.year * 12 + now.month
    m = re.match(r"(\d{4})[-/](\d{1,2})", v)
    if m:
        return int(m.group(1)) * 12 + int(m.group(2))
    m_yr = re.match(r"(\d{4})", v)
    if m_yr:
        return int(m_yr.group(1)) * 12 + 6
    return None


def detect_red_flags(resume: Resume, jd_text: str = "") -> list[RedFlag]:
    """Detect timeline gaps, overlaps, inflated titles, or JD copy-paste.

    Every flag is phrased strictly as an interview question, never as a rejection.
    """
    flags: list[RedFlag] = []
    intervals: list[tuple[int, int, str]] = []

    for exp in resume.experience:
        s = _parse_ym(exp.start)
        e = _parse_ym(exp.end)
        if s and e:
            intervals.append((s, e, exp.title))
            dur = e - s
            if re.search(r"\b(architect|principal|lead|head|vp|director|ninja)\b", exp.title, re.IGNORECASE) and dur < 14:
                flags.append(
                    RedFlag(
                        category="Title Scope",
                        detail=f"'{exp.title}' at {exp.company} ({exp.start} - {exp.end})",
                        interview_question=(
                            f"In your role as {exp.title} at {exp.company}, what was the team size "
                            "and which architectural decisions did you personally own?"
                        ),
                    )
                )

    intervals.sort(key=lambda x: x[0])
    for i in range(1, len(intervals)):
        prev_s, prev_e, prev_t = intervals[i - 1]
        cur_s, cur_e, cur_t = intervals[i]
        if cur_s < prev_e - 1:
            flags.append(
                RedFlag(
                    category="Timeline Overlap",
                    detail=f"'{prev_t}' overlaps with '{cur_t}'",
                    interview_question=(
                        f"Your timeline shows an overlap between {prev_t} and {cur_t} — "
                        "was one of these part-time, consulting, or an academic project?"
                    ),
                )
            )
        elif cur_s - prev_e > 6:
            gap_months = cur_s - prev_e
            flags.append(
                RedFlag(
                    category="Timeline Gap",
                    detail=f"{gap_months}-month gap between '{prev_t}' and '{cur_t}'",
                    interview_question=(
                        f"Could you share what you worked on or explored during the {gap_months}-month "
                        f"transition between {prev_t} and {cur_t}?"
                    ),
                )
            )

    if jd_text:
        jd_lines = {ln.strip().lower() for ln in jd_text.splitlines() if len(ln.strip()) > 35}
        for ln in resume.raw_text.splitlines():
            if ln.strip().lower() in jd_lines:
                flags.append(
                    RedFlag(
                        category="JD Wording Echo",
                        detail="Resume contains a phrase closely mirroring the JD",
                        interview_question=(
                            "Could you walk us through a concrete project where you applied this "
                            "requirement in production?"
                        ),
                    )
                )
                break

    return flags


def detect_hidden_gems(scores: list[CandidateScore], resumes_by_id: dict[str, Resume]) -> list[CandidateScore]:
    """Tag candidates in the bottom half of keyword/embedding match whose transferable score is in the top 20%."""
    if len(scores) < 4:
        return scores

    emb_vals = np.array([s.embedding_score for s in scores])
    trans_vals = np.array([s.transferable_score for s in scores])

    emb_median = float(np.median(emb_vals))
    trans_top20 = float(np.percentile(trans_vals, 80))

    for s in scores:
        s.badges = [b for b in s.badges if b not in {"Hidden gem", "Shortlisted", "Flag"}]
        if s.embedding_score <= emb_median and s.transferable_score >= trans_top20:
            res = resumes_by_id.get(s.resume_id)
            alt_skills = ", ".join(res.skills[:4]) if res else "adjacent stack"
            s.badges.append("Hidden gem")
            s.hidden_gem_reason = (
                f"Keyword match is {s.embedding_score:.0f}/100 (bottom half), but transferable engineering "
                f"depth is {s.transferable_score:.0f}/100 (top 20%) via {alt_skills} and shipped outcomes."
            )
            # Lift total slightly so hidden gems surface visibly while staying honest
            s.total = round(min(100.0, max(s.total, (s.total * 0.65) + (s.transferable_score * 0.35))), 1)
            s.fit_band = "Strong" if s.total >= 75.0 else ("Good" if s.total >= 55.0 else "Developing")

        if s.red_flags:
            s.badges.append("Flag")
        if s.decision == "shortlisted":
            s.badges.append("Shortlisted")

    return sorted(scores, key=lambda x: x.total, reverse=True)


def apply_calibration(
    scores: list[CandidateScore],
    resumes_by_id: dict[str, Resume],
    samples: list[CalibrationSample],
) -> tuple[list[CandidateScore], str]:
    """Adjust scoring weights and preference boost based on 3-5 recruiter calibration votes."""
    if not samples:
        return scores, "No calibration samples provided."

    liked_skills: set[str] = set()
    disliked_skills: set[str] = set()
    notes: list[str] = []

    for smp in samples:
        res = resumes_by_id.get(smp.resume_id)
        if not res:
            continue
        if smp.note.strip():
            notes.append(f"{res.name}: {smp.note.strip()}")
        if smp.vote == "up":
            liked_skills.update(sk.lower() for sk in res.skills)
        else:
            disliked_skills.update(sk.lower() for sk in res.skills)

    # Skills uniquely associated with up-voted vs down-voted samples
    prefer_skills = liked_skills - disliked_skills
    downweight_skills = disliked_skills - liked_skills

    for s in scores:
        res = resumes_by_id.get(s.resume_id)
        if not res:
            continue
        res_skills = {sk.lower() for sk in res.skills}
        pos_overlap = len(res_skills & prefer_skills)
        neg_overlap = len(res_skills & downweight_skills)

        # Small bounded calibration adjustment (-8 to +10 points)
        delta = min(10.0, pos_overlap * 2.5) - min(8.0, neg_overlap * 2.0)

        # Also reward transferable depth if recruiter up-voted a non-exact-stack candidate
        if any(smp.vote == "up" and s.transferable_score >= 70 for smp in samples):
            delta += (s.transferable_score - 60.0) * 0.12

        s.total = round(max(0.0, min(100.0, s.total + delta)), 1)
        s.fit_band = "Strong" if s.total >= 75.0 else ("Good" if s.total >= 55.0 else "Developing")

    pref_note = (
        f"Calibrated from {len(samples)} samples. Boosted signals: {', '.join(sorted(prefer_skills)[:5]) or 'transferable depth'}."
    )
    if notes:
        pref_note += " Notes: " + "; ".join(notes[:3])

    return sorted(scores, key=lambda x: x.total, reverse=True), pref_note


def anonymize_resume(resume: Resume) -> Resume:
    """Strip name, email, location, and potential demographic cues for bias audit."""
    cleaned = resume.raw_text
    for token in [resume.name, resume.email, resume.location]:
        if token and token != "Not specified":
            cleaned = re.sub(re.escape(token), "[REDACTED]", cleaned, flags=re.IGNORECASE)
    return resume.model_copy(
        update={
            "name": f"Candidate-{resume.id}",
            "email": "",
            "location": "Redacted",
            "raw_text": cleaned,
        }
    )


async def run_bias_audit(
    resumes: list[Resume],
    role: RoleCriteria,
    original_scores: list[CandidateScore],
) -> BiasAuditResult:
    """Compare original vs anonymized rankings to surface potential ranking drift."""
    anon_resumes = [anonymize_resume(r) for r in resumes]
    anon_scores = await score_resumes_pipeline(anon_resumes, role, top_n=len(anon_resumes))

    orig_rank = {s.resume_id: idx + 1 for idx, s in enumerate(original_scores)}
    orig_score_map = {s.resume_id: s for s in original_scores}
    anon_rank = {s.resume_id: idx + 1 for idx, s in enumerate(anon_scores)}
    anon_score_map = {s.resume_id: s for s in anon_scores}

    rows: list[BiasAuditRow] = []
    flagged: list[str] = []

    for s in original_scores:
        rid = s.resume_id
        r_orig = orig_rank[rid]
        r_anon = anon_rank.get(rid, r_orig)
        delta = r_orig - r_anon
        rows.append(
            BiasAuditRow(
                resume_id=rid,
                candidate_name=s.candidate_name,
                original_rank=r_orig,
                anonymized_rank=r_anon,
                rank_delta=delta,
                original_score=orig_score_map[rid].total,
                anonymized_score=anon_score_map[rid].total if rid in anon_score_map else s.total,
            )
        )
        if abs(delta) >= 3:
            flagged.append(f"{s.candidate_name}: rank shifted by {delta:+d} when anonymized")

    deltas = [abs(r.rank_delta) for r in rows] or [0]
    return BiasAuditResult(
        mean_abs_rank_shift=round(float(np.mean(deltas)), 2),
        max_rank_shift=max(deltas),
        flagged_discrepancies=flagged,
        rows=rows[:20],
    )
