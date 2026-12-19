from __future__ import annotations

import re

from backend.data.platforms import CURATED_PLATFORMS
from backend.schemas import BiasWordingFinding, JobPostResult, PlatformRecommendation

BIAS_WORDING_RULES = [
    (r"\brockstar\b|\bninja\b|\bguru\b|\bwizard\b", "Role Jargon", "Use clear, inclusive titles like 'experienced engineer' or 'specialist'."),
    (r"\byoung\b|\benergetic\b|\bdigital native\b|\bfresh blood\b", "Age-coded", "Focus on skills and adaptability rather than age-coded adjectives."),
    (r"\bmanpower\b|\bchairman\b|\bhe/she\b|\bhis/her\b", "Gendered", "Use gender-neutral phrasing such as 'team capacity', 'chairperson', or 'they/their'."),
    (r"\baggressive\b|\bdominant\b|\balpha\b", "Masculine-coded", "Replace with 'proactive', 'results-driven', or 'collaborative'."),
]


def check_bias_wording(text: str) -> list[BiasWordingFinding]:
    findings: list[BiasWordingFinding] = []
    for pattern, category, suggestion in BIAS_WORDING_RULES:
        for m in re.finditer(pattern, text, re.IGNORECASE):
            findings.append(
                BiasWordingFinding(
                    phrase=m.group(0),
                    category=category,
                    suggestion=suggestion,
                )
            )
    return findings


def generate_job_post(
    jd_text: str,
    title: str = "Full-Stack Product Engineer",
    role_type: str = "tech",
    experience_band: str = "experienced",
) -> JobPostResult:
    """Create a bias-checked job post, per-platform versions, and rank curated platforms."""
    findings = check_bias_wording(jd_text)

    clean_post = jd_text.strip()
    clean_post = re.sub(r"\brockstar\b|\bninja\b|\bguru\b", "experienced builder", clean_post, flags=re.IGNORECASE)
    clean_post = re.sub(r"\bmanpower\b", "team capacity", clean_post, flags=re.IGNORECASE)
    clean_post = re.sub(r"\baggressive\b", "proactive", clean_post, flags=re.IGNORECASE)

    platform_versions = {
        "LinkedIn": (
            f"We're hiring: {title}\n\n"
            f"{clean_post[:600]}\n\n"
            "Why join us: High ownership, clear engineering craft, and fast feedback loops.\n"
            "#Hiring #IndiaTech #Engineering"
        ),
        "Naukri": (
            f"Job Title: {title}\n"
            f"Target Experience: {experience_band.title()}\n\n"
            f"{clean_post[:700]}\n\n"
            "Please include your Notice Period, Current/Expected CTC, and Preferred Location when applying."
        ),
        "Wellfound": (
            f"{title} (Startup Product Team)\n\n"
            f"{clean_post[:550]}\n\n"
            "Note: We value shipped projects and problem-solving depth—non-traditional stacks welcome!"
        ),
        "Internshala": (
            f"Opportunity: {title} ({experience_band.title()})\n\n"
            f"{clean_post[:500]}\n\n"
            "What you'll learn: Production code reviews, automated testing, and shipping real features."
        ),
        "Company Careers Page": clean_post,
    }

    ranked: list[PlatformRecommendation] = []
    for p in CURATED_PLATFORMS:
        fit = 60.0
        tags = set(p["best_for"])
        if role_type.lower() in tags:
            fit += 18.0
        if experience_band.lower() in tags:
            fit += 16.0
        if "free" in p["free_or_paid"].lower():
            fit += 4.0

        reason = (
            f"Matches '{role_type}' + '{experience_band}' target; {p['audience_type'].lower()}."
        )
        ranked.append(
            PlatformRecommendation(
                platform=p["platform"],
                rank=0,
                audience_type=p["audience_type"],
                free_or_paid=p["free_or_paid"],
                fresher_vs_experienced=p["fresher_vs_experienced"],
                best_for=", ".join(p["best_for"]),
                approximate_cost=p["approximate_cost"],
                fit_score=round(min(99.0, fit), 1),
                reason=reason,
            )
        )

    ranked.sort(key=lambda x: x.fit_score, reverse=True)
    for idx, item in enumerate(ranked, start=1):
        item.rank = idx

    return JobPostResult(
        title=title,
        clean_post=clean_post,
        bias_findings=findings,
        platform_versions=platform_versions,
        recommended_platforms=ranked,
    )
