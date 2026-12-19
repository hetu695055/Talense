export type FitBand = 'Strong' | 'Good' | 'Developing';
export type DecisionStatus = 'pending' | 'shortlisted' | 'on_hold' | 'rejected';
export type CriterionTier = 'must_have' | 'nice_to_have' | 'deal_breaker';
export type ConfidenceLevel = 'High' | 'Medium' | 'Low';

export interface ExperienceItem {
  title: string;
  company: string;
  start: string;
  end: string;
  summary: string;
}

export interface Resume {
  id: string;
  name: string;
  email: string;
  skills: string[];
  experience: ExperienceItem[];
  projects: string[];
  notice_period: string;
  ctc: string;
  location: string;
  is_fresher: boolean;
  raw_text: string;
  is_synthetic: boolean;
}

export interface Criterion {
  id: string;
  name: string;
  tier: CriterionTier;
  weight: number;
  keywords: string[];
}

export interface RoleCriteria {
  role_id: string;
  title: string;
  department: string;
  location: string;
  experience_level: string;
  jd_text: string;
  criteria: Criterion[];
}

export interface CriterionScore {
  criterion_id: string;
  name: string;
  tier: CriterionTier;
  score: number;
  weight: number;
  evidence_quote: string;
  quote_verified: boolean;
  match_type: 'exact' | 'fuzzy' | 'none';
  missing: string;
  confidence: ConfidenceLevel;
}

export interface RedFlag {
  category: string;
  detail: string;
  interview_question: string;
}

export interface CandidateScore {
  resume_id: string;
  candidate_name: string;
  fit_band: FitBand;
  total: number;
  embedding_score: number;
  transferable_score: number;
  criteria: CriterionScore[];
  badges: string[];
  top_reasons: string[];
  hidden_gem_reason: string;
  red_flags: RedFlag[];
  decision: DecisionStatus;
}

export interface CalibrationSample {
  resume_id: string;
  vote: 'up' | 'down';
  note: string;
}

export interface BiasAuditRow {
  resume_id: string;
  candidate_name: string;
  original_rank: number;
  anonymized_rank: number;
  rank_delta: number;
  original_score: number;
  anonymized_score: number;
}

export interface BiasAuditResult {
  mean_abs_rank_shift: number;
  max_rank_shift: number;
  flagged_discrepancies: string[];
  rows: BiasAuditRow[];
}

export interface SkillRoadmapItem {
  skill: string;
  source_type: string;
  url: string;
}

export interface FeedbackReport {
  resume_id: string;
  candidate_name: string;
  outcome: 'shortlisted' | 'on_hold' | 'rejected';
  fit_band: FitBand;
  overall_snapshot: string;
  strengths: string[];
  areas_to_improve: string[];
  resume_quality_tips: string[];
  skill_roadmap: SkillRoadmapItem[];
  next_step: string;
  email_subject: string;
  email_html: string;
  approved: boolean;
}

export interface InterviewQuestion {
  question: string;
  focus_area: string;
  what_to_listen_for: string;
}

export interface InterviewKit {
  resume_id: string;
  candidate_name: string;
  questions: InterviewQuestion[];
  outreach_email_subject: string;
  outreach_email_body: string;
}

export interface BiasWordingFinding {
  phrase: string;
  category: string;
  suggestion: string;
}

export interface PlatformRecommendation {
  platform: string;
  rank: number;
  audience_type: string;
  free_or_paid: string;
  fresher_vs_experienced: string;
  best_for: string;
  approximate_cost: string;
  fit_score: number;
  reason: string;
}

export interface JobPostResult {
  title: string;
  clean_post: string;
  bias_findings: BiasWordingFinding[];
  platform_versions: Record<string, string>;
  recommended_platforms: PlatformRecommendation[];
}

export interface SampleJD {
  id: string;
  title: string;
  department: string;
  location: string;
  experience_level: string;
  jd_text: string;
}
