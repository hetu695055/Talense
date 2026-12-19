from __future__ import annotations

import csv
import io
import os
import smtplib
from datetime import datetime
from email.mime.text import MIMEText
from typing import Literal

from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas

from backend.data.platforms import TRUSTED_SKILL_SOURCES
from backend.schemas import (
    CandidateScore,
    FeedbackReport,
    InterviewKit,
    InterviewQuestion,
    Resume,
    RoleCriteria,
    SkillRoadmapItem,
)


def _pick_skill_roadmap(score: CandidateScore) -> list[SkillRoadmapItem]:
    items: list[SkillRoadmapItem] = []
    seen: set[str] = set()
    for cs in score.criteria:
        if cs.missing:
            for raw_kw in cs.missing.split(","):
                kw = raw_kw.strip()
                key = kw.lower()
                if key in TRUSTED_SKILL_SOURCES and key not in seen:
                    src_type, url = TRUSTED_SKILL_SOURCES[key]
                    items.append(SkillRoadmapItem(skill=kw, source_type=src_type, url=url))
                    seen.add(key)
                if len(items) >= 3:
                    return items
    if not items:
        src_type, url = TRUSTED_SKILL_SOURCES["default"]
        items.append(SkillRoadmapItem(skill="System Design & Testing", source_type=src_type, url=url))
    return items


def build_feedback_report(
    score: CandidateScore,
    resume: Resume,
    role: RoleCriteria,
    outcome: Literal["shortlisted", "on_hold", "rejected"] | None = None,
) -> FeedbackReport:
    """Build a candidate-safe, guardrail-compliant feedback report with 3 distinct tones."""
    resolved_outcome = outcome or (
        "shortlisted"
        if score.decision == "shortlisted" or score.fit_band == "Strong"
        else ("on_hold" if score.decision == "on_hold" or score.fit_band == "Good" else "rejected")
    )

    strengths = [
        f"{cs.name}: evidenced by \"{cs.evidence_quote[:110]}\""
        for cs in sorted(score.criteria, key=lambda c: c.score, reverse=True)
        if cs.quote_verified and cs.evidence_quote
    ][:4]
    if not strengths:
        strengths = [f"Relevant background in {', '.join(resume.skills[:4]) or 'software delivery'}."]

    areas = [
        f"Strengthen {cs.name} (missing: {cs.missing})"
        for cs in score.criteria
        if cs.missing and cs.score < 75
    ][:4]
    if not areas:
        areas = ["Add more quantified latency, scale, or user-impact metrics to recent project bullets."]

    tips = [
        "Lead project bullets with measurable outcomes (e.g., '% latency reduction', 'users served', 'test coverage %').",
        "Keep skills grouped clearly by proficiency and ensure notice period / location are easy to spot.",
        "Include links to live demos or tested repositories where applicable.",
    ]

    roadmap = _pick_skill_roadmap(score)

    if resolved_outcome == "shortlisted":
        subject = f"Next Steps for {role.title} — Application Update"
        next_step = f"You have been shortlisted for an interview for {role.title}. Our team will coordinate available slots shortly."
        intro = f"Thank you for applying for the <strong>{role.title}</strong> role. We are excited to move forward with your application."
    elif resolved_outcome == "on_hold":
        subject = f"Application Status & Feedback for {role.title}"
        next_step = f"We are keeping your profile on file for {role.title} and upcoming openings that match your strengths."
        intro = f"Thank you for your interest in <strong>{role.title}</strong>. Your profile is currently on hold while we finalize our interview slate."
    else:
        subject = f"Feedback on Your Application for {role.title}"
        next_step = "While we are not moving forward right now, we encourage you to reapply as you build on the areas below."
        intro = f"Thank you for taking the time to apply for <strong>{role.title}</strong>. We wanted to share constructive feedback from our review."

    strengths_html = "".join(f"<li>{s}</li>" for s in strengths)
    areas_html = "".join(f"<li>{a}</li>" for a in areas)
    tips_html = "".join(f"<li>{t}</li>" for t in tips)
    roadmap_html = "".join(
        f"<li><strong>{r.skill}</strong> — <a href='{r.url}'>{r.source_type}</a></li>" for r in roadmap
    )

    email_html = f"""
    <div style="font-family: Inter, Arial, sans-serif; max-width: 620px; color: #1E293B; line-height: 1.6;">
      <p>Hi {resume.name},</p>
      <p>{intro}</p>
      <p><strong>Overall Snapshot:</strong> {score.fit_band} alignment</p>
      <p><strong>Key Strengths</strong></p>
      <ul>{strengths_html}</ul>
      <p><strong>Areas to Strengthen</strong></p>
      <ul>{areas_html}</ul>
      <p><strong>Resume Quality Tips</strong></p>
      <ul>{tips_html}</ul>
      <p><strong>Suggested Skill Roadmap</strong></p>
      <ul>{roadmap_html}</ul>
      <p><strong>Next Step:</strong> {next_step}</p>
      <hr style="border:none;border-top:1px solid #E2E8F0;margin:20px 0;" />
      <p style="font-size:12px;color:#64748B;">
        Note: This feedback was reviewed and approved by a human recruiter. In accordance with India's DPDP Act principles,
        your data is used solely for recruitment evaluation. Reply "UNSUBSCRIBE" to opt out of future updates.
      </p>
    </div>
    """.strip()

    return FeedbackReport(
        resume_id=resume.id,
        candidate_name=resume.name,
        outcome=resolved_outcome,
        fit_band=score.fit_band,
        overall_snapshot=f"{score.fit_band} alignment",
        strengths=strengths,
        areas_to_improve=areas,
        resume_quality_tips=tips,
        skill_roadmap=roadmap,
        next_step=next_step,
        email_subject=subject,
        email_html=email_html,
        approved=False,
    )


def generate_feedback_pdf(report: FeedbackReport) -> bytes:
    buf = io.BytesIO()
    c = canvas.Canvas(buf, pagesize=A4)
    width, height = A4
    y = height - 50

    c.setFont("Helvetica-Bold", 15)
    c.drawString(48, y, f"Candidate Feedback Report — {report.candidate_name}")
    y -= 24
    c.setFont("Helvetica", 11)
    c.drawString(48, y, f"Overall Snapshot: {report.overall_snapshot} | Outcome: {report.outcome.replace('_', ' ').title()}")
    y -= 28

    def draw_section(title: str, items: list[str]) -> None:
        nonlocal y
        if y < 100:
            c.showPage()
            y = height - 50
        c.setFont("Helvetica-Bold", 12)
        c.drawString(48, y, title)
        y -= 18
        c.setFont("Helvetica", 10)
        for item in items:
            c.drawString(60, y, f"• {item[:95]}")
            y -= 15

    draw_section("Key Strengths", report.strengths)
    y -= 8
    draw_section("Areas to Improve", report.areas_to_improve)
    y -= 8
    draw_section("Resume Quality Tips", report.resume_quality_tips)
    y -= 8
    draw_section("Skill Roadmap", [f"{r.skill} ({r.source_type}): {r.url}" for r in report.skill_roadmap])
    y -= 12
    c.setFont("Helvetica-Bold", 10)
    c.drawString(48, y, f"Next Step: {report.next_step[:95]}")

    c.save()
    return buf.getvalue()


def send_test_email(report: FeedbackReport, recipient: str) -> tuple[bool, str]:
    """Send a test email to the team's own inbox via SMTP if configured, else simulate safely."""
    host = os.getenv("SMTP_HOST", "").strip()
    user = os.getenv("SMTP_USER", "").strip()
    password = os.getenv("SMTP_PASSWORD", "").strip()
    port = int(os.getenv("SMTP_PORT", "587"))
    sender = os.getenv("SMTP_FROM", user or "talentlens-demo@example.com").strip()

    if host and user and password:
        msg = MIMEText(report.email_html, "html")
        msg["Subject"] = f"[TEST] {report.email_subject}"
        msg["From"] = sender
        msg["To"] = recipient
        with smtplib.SMTP(host, port, timeout=10) as server:
            server.starttls()
            server.login(user, password)
            server.sendmail(sender, [recipient], msg.as_string())
        return True, f"Test email sent via SMTP to {recipient}"

    return True, f"Simulated test send logged for {recipient} (configure SMTP_HOST/USER/PASSWORD for live delivery)"


def export_shortlist_csv(scores: list[CandidateScore], resumes_by_id: dict[str, Resume]) -> str:
    buf = io.StringIO()
    writer = csv.writer(buf)
    writer.writerow([
        "Rank", "Candidate Name", "Fit Band", "Total Score", "Decision", "Badges",
        "Notice Period", "CTC", "Location", "Fresher", "Top Reasons",
    ])
    for idx, s in enumerate(scores, start=1):
        res = resumes_by_id.get(s.resume_id)
        writer.writerow([
            idx,
            s.candidate_name,
            s.fit_band,
            s.total,
            s.decision,
            ", ".join(s.badges),
            res.notice_period if res else "",
            res.ctc if res else "",
            res.location if res else "",
            "Yes" if (res and res.is_fresher) else "No",
            " | ".join(s.top_reasons),
        ])
    return buf.getvalue()


def build_interview_kit(score: CandidateScore, resume: Resume, role: RoleCriteria) -> InterviewKit:
    """Generate 5 tailored interview questions + a draft outreach email."""
    questions: list[InterviewQuestion] = []
    for cs in sorted(score.criteria, key=lambda c: c.score)[:2]:
        questions.append(
            InterviewQuestion(
                question=f"We noticed {cs.name} wasn't deeply detailed in your resume. Walk us through how you'd approach a real-world task here.",
                focus_area=cs.name[:60],
                what_to_listen_for="Clear fundamentals, debugging approach, and honest awareness of tradeoffs.",
            )
        )
    for cs in sorted(score.criteria, key=lambda c: c.score, reverse=True)[:2]:
        if cs.evidence_quote:
            questions.append(
                InterviewQuestion(
                    question=f"You mentioned: \"{cs.evidence_quote[:90]}\". What was the hardest technical bottleneck you solved there?",
                    focus_area=cs.name[:60],
                    what_to_listen_for="Ownership, concrete metrics, and architecture decisions.",
                )
            )
    while len(questions) < 5:
        questions.append(
            InterviewQuestion(
                question=f"In {role.title}, how do you balance shipping speed with automated testing and production reliability?",
                focus_area="Engineering Judgment",
                what_to_listen_for="Pragmatic testing strategy and post-incident learning.",
            )
        )

    outreach_subject = f"Interview Invitation: {role.title} — {resume.name}"
    outreach_body = (
        f"Hi {resume.name},\n\n"
        f"We reviewed your background (including {', '.join(resume.skills[:4])}) for our {role.title} role "
        f"in {role.location} and would love to schedule a 30-minute conversation.\n\n"
        "Could you share 2-3 time slots that work for you this week?\n\n"
        "Best regards,\nHiring Team"
    )
    return InterviewKit(
        resume_id=resume.id,
        candidate_name=resume.name,
        questions=questions[:5],
        outreach_email_subject=outreach_subject,
        outreach_email_body=outreach_body,
    )
