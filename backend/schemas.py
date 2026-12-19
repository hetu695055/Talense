from __future__ import annotations

from datetime import datetime
from typing import Literal, Optional
from pydantic import BaseModel, Field


FitBand = Literal["Strong", "Good", "Developing"]
DecisionStatus = Literal["pending", "shortlisted", "on_hold", "rejected"]
CriterionTier = Literal["must_have", "nice_to_have", "deal_breaker"]
ConfidenceLevel = Literal["High", "Medium", "Low"]


class ExperienceItem(BaseModel):
    title: str
    company: str
    start: str
    end: str
    summary: str = ""


class Resume(BaseModel):
    id: str
    name: str
    email: str = ""
    skills: list[str] = Field(default_factory=list)
    experience: list[ExperienceItem] = Field(default_factory=list)
    projects: list[str] = Field(default_factory=list)
    notice_period: str = "Not specified"
    ctc: str = "Not specified"
    location: str = "Not specified"
    is_fresher: bool = False
    raw_text: str
    is_synthetic: bool = True


class Criterion(BaseModel):
    id: str
    name: str
    tier: CriterionTier
    weight: float = Field(ge=0.0, le=5.0, default=1.0)
    keywords: list[str] = Field(default_factory=list)


class RoleCriteria(BaseModel):
    role_id: str = "default-role"
    title: str
    department: str = "Engineering"
    location: str = "Bengaluru / Hybrid"
    experience_level: str = "1-4 years"
    jd_text: str
    criteria: list[Criterion] = Field(default_factory=list)


class CriterionScore(BaseModel):
    criterion_id: str
    name: str
    tier: CriterionTier
    score: float = Field(ge=0.0, le=100.0)
    weight: float = 1.0
    evidence_quote: str = ""
    quote_verified: bool = False
    match_type: Literal["exact", "fuzzy", "none"] = "none"
    missing: str = ""
    confidence: ConfidenceLevel = "Medium"


class RedFlag(BaseModel):
    category: str
    detail: str
    interview_question: str


class CandidateScore(BaseModel):
    resume_id: str
    candidate_name: str
    fit_band: FitBand
    total: float = Field(ge=0.0, le=100.0)
    embedding_score: float = Field(ge=0.0, le=100.0)
    transferable_score: float = Field(ge=0.0, le=100.0)
    criteria: list[CriterionScore] = Field(default_factory=list)
    badges: list[str] = Field(default_factory=list)
    top_reasons: list[str] = Field(default_factory=list)
    hidden_gem_reason: str = ""
    red_flags: list[RedFlag] = Field(default_factory=list)
    decision: DecisionStatus = "pending"


class CalibrationSample(BaseModel):
    resume_id: str
    vote: Literal["up", "down"]
    note: str = ""


class CalibrationRequest(BaseModel):
    role_id: str
    samples: list[CalibrationSample]


class BiasAuditRow(BaseModel):
    resume_id: str
    candidate_name: str
    original_rank: int
    anonymized_rank: int
    rank_delta: int
    original_score: float
    anonymized_score: float


class BiasAuditResult(BaseModel):
    mean_abs_rank_shift: float
    max_rank_shift: int
    flagged_discrepancies: list[str] = Field(default_factory=list)
    rows: list[BiasAuditRow] = Field(default_factory=list)


class SkillRoadmapItem(BaseModel):
    skill: str
    source_type: str
    url: str


class FeedbackReport(BaseModel):
    resume_id: str
    candidate_name: str
    outcome: Literal["shortlisted", "on_hold", "rejected"]
    fit_band: FitBand
    overall_snapshot: str
    strengths: list[str] = Field(default_factory=list)
    areas_to_improve: list[str] = Field(default_factory=list)
    resume_quality_tips: list[str] = Field(default_factory=list)
    skill_roadmap: list[SkillRoadmapItem] = Field(default_factory=list)
    next_step: str
    email_subject: str
    email_html: str
    approved: bool = False
    sent_at: Optional[datetime] = None


class InterviewQuestion(BaseModel):
    question: str
    focus_area: str
    what_to_listen_for: str


class InterviewKit(BaseModel):
    resume_id: str
    candidate_name: str
    questions: list[InterviewQuestion] = Field(default_factory=list)
    outreach_email_subject: str
    outreach_email_body: str


class BiasWordingFinding(BaseModel):
    phrase: str
    category: str
    suggestion: str


class PlatformRecommendation(BaseModel):
    platform: str
    rank: int
    audience_type: str
    free_or_paid: str
    fresher_vs_experienced: str
    best_for: str
    approximate_cost: str
    fit_score: float
    reason: str


class JobPostResult(BaseModel):
    title: str
    clean_post: str
    bias_findings: list[BiasWordingFinding] = Field(default_factory=list)
    platform_versions: dict[str, str] = Field(default_factory=dict)
    recommended_platforms: list[PlatformRecommendation] = Field(default_factory=list)
