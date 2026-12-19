import React, { useEffect, useState } from 'react';
import {
  ArrowLeft,
  CheckCircle2,
  Download,
  Flag,
  Mail,
  MessageSquare,
  Send,
  Sparkles,
  AlertTriangle,
} from 'lucide-react';
import { api } from '../api';
import type {
  CandidateScore,
  DecisionStatus,
  FeedbackReport,
  InterviewKit,
  Resume,
} from '../types';

interface Props {
  roleId: string;
  score: CandidateScore;
  resume?: Resume;
  onBack: () => void;
  onDecision: (resumeId: string, decision: DecisionStatus) => Promise<void>;
}

const FIT_BADGE_CLASS: Record<string, string> = {
  Strong: 'bg-green-50 text-green-700 border-green-200',
  Good: 'bg-amber-50 text-amber-700 border-amber-200',
  Developing: 'bg-red-50 text-red-700 border-red-200',
};

export const CandidateDetail: React.FC<Props> = ({
  roleId,
  score,
  resume,
  onBack,
  onDecision,
}) => {
  const [tab, setTab] = useState<'reasoning' | 'strengths' | 'flags' | 'interview' | 'feedback'>(
    'reasoning',
  );
  const [kit, setKit] = useState<InterviewKit | null>(null);
  const [feedback, setFeedback] = useState<FeedbackReport | null>(null);
  const [outcome, setOutcome] = useState<'shortlisted' | 'on_hold' | 'rejected'>(
    score.decision === 'shortlisted'
      ? 'shortlisted'
      : score.decision === 'rejected'
        ? 'rejected'
        : 'on_hold',
  );
  const [testRecipient, setTestRecipient] = useState('team-demo-inbox@example.com');
  const [sendStatus, setSendStatus] = useState('');

  // Keyboard shortcuts: S = Shortlist, H = Hold, R = Reject
  useEffect(() => {
    const handler = (e: KeyboardEvent) => {
      const tag = (e.target as HTMLElement)?.tagName;
      if (tag === 'INPUT' || tag === 'TEXTAREA' || tag === 'SELECT') return;
      const k = e.key.toLowerCase();
      if (k === 's') onDecision(score.resume_id, 'shortlisted');
      if (k === 'h') onDecision(score.resume_id, 'on_hold');
      if (k === 'r') onDecision(score.resume_id, 'rejected');
    };
    window.addEventListener('keydown', handler);
    return () => window.removeEventListener('keydown', handler);
  }, [score.resume_id, onDecision]);

  useEffect(() => {
    if (tab === 'interview' && !kit) {
      api.getInterviewKit(roleId, score.resume_id).then(setKit).catch(() => {});
    }
    if (tab === 'feedback') {
      api.getFeedbackDraft(roleId, score.resume_id, outcome).then(setFeedback).catch(() => {});
    }
  }, [tab, roleId, score.resume_id, outcome, kit]);

  const handleSendTest = async () => {
    if (!feedback) return;
    const res = await api.sendTestEmail(roleId, testRecipient, feedback);
    setSendStatus(res.message);
  };

  const renderHighlightedResume = () => {
    if (!resume) return null;
    const quotes = score.criteria
      .filter((c) => c.quote_verified && c.evidence_quote)
      .map((c) => c.evidence_quote);

    return (
      <div className="bg-slate-50 border border-slate-200 rounded-xl p-4 text-xs text-slate-700 whitespace-pre-wrap leading-relaxed max-h-[520px] overflow-y-auto">
        {resume.raw_text.split('\n').map((line, i) => {
          const isMatched = quotes.some(
            (q) => q.length > 8 && line.toLowerCase().includes(q.toLowerCase().slice(0, 24)),
          );
          return (
            <div key={i} className={isMatched ? 'bg-blue-100/80 text-blue-950 px-1.5 py-0.5 rounded my-0.5 font-medium' : ''}>
              {line || '\u00A0'}
            </div>
          );
        })}
      </div>
    );
  };

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="bg-white border border-slate-200 rounded-xl p-6 shadow-sm">
        <div className="flex flex-wrap items-center justify-between gap-4">
          <div className="flex items-center gap-3">
            <button
              onClick={onBack}
              className="p-2 rounded-lg border border-slate-200 hover:bg-slate-50 text-slate-600"
            >
              <ArrowLeft className="w-4 h-4" />
            </button>
            <div>
              <div className="flex items-center gap-2.5">
                <h2 className="text-lg font-bold text-slate-900">{score.candidate_name}</h2>
                <span
                  className={`text-xs font-semibold px-2.5 py-0.5 rounded-full border ${
                    FIT_BADGE_CLASS[score.fit_band]
                  }`}
                >
                  {score.fit_band} Fit · {score.total.toFixed(0)}/100
                </span>
                {score.badges.includes('Hidden gem') && (
                  <span className="text-xs font-medium px-2.5 py-0.5 rounded-full bg-blue-50 text-blue-700 border border-blue-200">
                    Hidden gem
                  </span>
                )}
              </div>
              {resume && (
                <p className="text-xs text-slate-500 mt-1">
                  {resume.location} · Notice: {resume.notice_period} · CTC: {resume.ctc} ·{' '}
                  {resume.is_fresher ? 'Fresher' : 'Experienced'}
                </p>
              )}
            </div>
          </div>

          <div className="flex items-center gap-2">
            <span className="text-[11px] text-slate-400 mr-1 hidden sm:inline">
              Shortcuts: S / H / R
            </span>
            <button
              onClick={() => onDecision(score.resume_id, 'shortlisted')}
              className={`px-3.5 py-2 rounded-lg text-xs font-medium border transition ${
                score.decision === 'shortlisted'
                  ? 'bg-blue-600 text-white border-blue-600'
                  : 'bg-white text-slate-700 border-slate-200 hover:border-blue-400'
              }`}
            >
              Shortlist (S)
            </button>
            <button
              onClick={() => onDecision(score.resume_id, 'on_hold')}
              className={`px-3.5 py-2 rounded-lg text-xs font-medium border transition ${
                score.decision === 'on_hold'
                  ? 'bg-slate-800 text-white border-slate-800'
                  : 'bg-white text-slate-700 border-slate-200 hover:border-slate-400'
              }`}
            >
              Hold (H)
            </button>
            <button
              onClick={() => onDecision(score.resume_id, 'rejected')}
              className={`px-3.5 py-2 rounded-lg text-xs font-medium border transition ${
                score.decision === 'rejected'
                  ? 'bg-slate-700 text-white border-slate-700'
                  : 'bg-white text-slate-700 border-slate-200 hover:border-slate-400'
              }`}
            >
              Reject (R)
            </button>
          </div>
        </div>

        {/* Tabs */}
        <div className="flex flex-wrap gap-2 mt-5 pt-4 border-t border-slate-100">
          {[
            { id: 'reasoning', label: 'Evidence Reasoning' },
            { id: 'strengths', label: 'Strengths / Weaknesses' },
            { id: 'flags', label: `Flags (${score.red_flags.length})` },
            { id: 'interview', label: 'Interview Kit' },
            { id: 'feedback', label: 'Feedback Email' },
          ].map((t) => (
            <button
              key={t.id}
              onClick={() => setTab(t.id as typeof tab)}
              className={`text-xs font-medium px-3.5 py-2 rounded-lg transition ${
                tab === t.id
                  ? 'bg-blue-600 text-white'
                  : 'bg-slate-100 text-slate-700 hover:bg-slate-200'
              }`}
            >
              {t.label}
            </button>
          ))}
        </div>
      </div>

      {/* Tab Content */}
      {tab === 'reasoning' && (
        <div className="grid grid-cols-1 lg:grid-cols-12 gap-6">
          <div className="lg:col-span-7 space-y-3">
            {score.hidden_gem_reason && (
              <div className="bg-blue-50 border border-blue-200 rounded-xl p-4 text-xs text-blue-900">
                <span className="font-semibold inline-flex items-center gap-1.5">
                  <Sparkles className="w-4 h-4 text-blue-600" /> Why Keyword Filters Would Miss This Candidate:
                </span>
                <p className="mt-1">{score.hidden_gem_reason}</p>
              </div>
            )}

            {score.criteria.map((cs) => (
              <div key={cs.criterion_id} className="bg-white border border-slate-200 rounded-xl p-4 shadow-sm">
                <div className="flex items-start justify-between gap-2">
                  <div>
                    <span className="text-sm font-semibold text-slate-900">{cs.name}</span>
                    <span className="ml-2 text-[11px] uppercase tracking-wide text-slate-500">
                      {cs.tier.replace('_', ' ')}
                    </span>
                  </div>
                  <div className="text-right">
                    <span className="text-sm font-bold text-slate-900">{cs.score.toFixed(0)}/100</span>
                    <span className="block text-[11px] text-slate-500">Confidence: {cs.confidence}</span>
                  </div>
                </div>

                {cs.evidence_quote ? (
                  <div className="mt-2.5 bg-blue-50/70 border border-blue-100 rounded-lg p-2.5 text-xs text-slate-800">
                    <div className="flex items-center gap-1.5 text-[11px] font-semibold text-blue-700 mb-1">
                      <CheckCircle2 className="w-3.5 h-3.5" />
                      Verified Resume Quote ({cs.match_type} match)
                    </div>
                    "{cs.evidence_quote}"
                  </div>
                ) : (
                  <div className="mt-2.5 text-xs text-slate-500 italic">
                    No verified quote found in resume text.
                  </div>
                )}

                {cs.missing && (
                  <div className="mt-2 text-xs text-slate-600">
                    <span className="font-medium text-slate-700">Missing / Gap:</span> {cs.missing}
                  </div>
                )}
              </div>
            ))}
          </div>

          <div className="lg:col-span-5 bg-white border border-slate-200 rounded-xl p-5 shadow-sm">
            <h3 className="text-sm font-semibold text-slate-900 mb-3">
              Resume Text (Verified Evidence Highlighted)
            </h3>
            {renderHighlightedResume()}
          </div>
        </div>
      )}

      {tab === 'strengths' && (
        <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
          <div className="bg-white border border-slate-200 rounded-xl p-6 shadow-sm">
            <h3 className="text-sm font-semibold text-slate-900 mb-3">Verified Strengths</h3>
            <ul className="space-y-2.5 text-xs text-slate-700">
              {score.criteria
                .filter((c) => c.score >= 65)
                .map((c) => (
                  <li key={c.criterion_id} className="p-3 rounded-lg bg-slate-50 border border-slate-200">
                    <span className="font-semibold text-slate-900">{c.name}</span> ({c.score.toFixed(0)}/100)
                    {c.evidence_quote && <p className="mt-1 text-slate-600">"{c.evidence_quote}"</p>}
                  </li>
                ))}
            </ul>
          </div>
          <div className="bg-white border border-slate-200 rounded-xl p-6 shadow-sm">
            <h3 className="text-sm font-semibold text-slate-900 mb-3">Gaps & Areas to Probe</h3>
            <ul className="space-y-2.5 text-xs text-slate-700">
              {score.criteria
                .filter((c) => c.missing || c.score < 65)
                .map((c) => (
                  <li key={c.criterion_id} className="p-3 rounded-lg bg-slate-50 border border-slate-200">
                    <span className="font-semibold text-slate-900">{c.name}</span>
                    <p className="mt-1 text-slate-600">{c.missing || 'Lower evidence density in resume.'}</p>
                  </li>
                ))}
            </ul>
          </div>
        </div>
      )}

      {tab === 'flags' && (
        <div className="bg-white border border-slate-200 rounded-xl p-6 shadow-sm space-y-3">
          <div>
            <h3 className="text-sm font-semibold text-slate-900">Verification Flags (Phrased as Interview Questions)</h3>
            <p className="text-xs text-slate-500">
              TalentLens never auto-rejects on timeline gaps or title anomalies. Every flag is framed as a neutral question.
            </p>
          </div>
          {score.red_flags.length === 0 ? (
            <p className="text-xs text-slate-600 py-4">No timeline gaps, overlaps, or title flags detected.</p>
          ) : (
            score.red_flags.map((rf, i) => (
              <div key={i} className="border border-slate-200 rounded-xl p-4 bg-slate-50">
                <div className="flex items-center gap-2 text-xs font-semibold text-slate-900">
                  <Flag className="w-4 h-4 text-blue-600" />
                  {rf.category} — {rf.detail}
                </div>
                <p className="mt-2 text-xs text-slate-700">
                  <span className="font-medium">Suggested Interview Question:</span> "{rf.interview_question}"
                </p>
              </div>
            ))
          )}
        </div>
      )}

      {tab === 'interview' && (
        <div className="bg-white border border-slate-200 rounded-xl p-6 shadow-sm space-y-5">
          {!kit ? (
            <p className="text-xs text-slate-500">Generating tailored interview kit...</p>
          ) : (
            <>
              <div>
                <h3 className="text-sm font-semibold text-slate-900 mb-3 flex items-center gap-2">
                  <MessageSquare className="w-4 h-4 text-blue-600" /> 5 Tailored Interview Questions
                </h3>
                <div className="space-y-3">
                  {kit.questions.map((q, i) => (
                    <div key={i} className="border border-slate-200 rounded-xl p-4 bg-slate-50/50">
                      <div className="text-xs font-semibold text-blue-700 mb-1">
                        Q{i + 1} · {q.focus_area}
                      </div>
                      <p className="text-sm text-slate-900 font-medium">{q.question}</p>
                      <p className="text-xs text-slate-500 mt-1">
                        Listen for: {q.what_to_listen_for}
                      </p>
                    </div>
                  ))}
                </div>
              </div>
              <div className="border-t border-slate-200 pt-4">
                <h4 className="text-xs font-semibold text-slate-900 mb-2">Draft Outreach Email</h4>
                <pre className="whitespace-pre-wrap text-xs text-slate-700 bg-slate-50 border border-slate-200 rounded-lg p-4 font-sans">
                  Subject: {kit.outreach_email_subject}
                  {'\n\n'}
                  {kit.outreach_email_body}
                </pre>
              </div>
            </>
          )}
        </div>
      )}

      {tab === 'feedback' && (
        <div className="bg-white border border-slate-200 rounded-xl p-6 shadow-sm space-y-4">
          <div className="flex flex-wrap items-center justify-between gap-3">
            <div>
              <h3 className="text-sm font-semibold text-slate-900 flex items-center gap-2">
                <Mail className="w-4 h-4 text-blue-600" /> Candidate-Safe Feedback Report
              </h3>
              <p className="text-xs text-slate-500">
                Never exposes internal scores, ranks, or other candidates. Human approval required before any send.
              </p>
            </div>
            <div className="flex items-center gap-2">
              {(['shortlisted', 'on_hold', 'rejected'] as const).map((o) => (
                <button
                  key={o}
                  onClick={() => setOutcome(o)}
                  className={`text-xs font-medium px-3 py-1.5 rounded-lg border ${
                    outcome === o
                      ? 'bg-blue-600 text-white border-blue-600'
                      : 'bg-white text-slate-700 border-slate-200'
                  }`}
                >
                  {o.replace('_', ' ')}
                </button>
              ))}
            </div>
          </div>

          {feedback && (
            <div className="space-y-4">
              <div>
                <label className="block text-xs font-medium text-slate-700 mb-1">Email Subject (Editable)</label>
                <input
                  value={feedback.email_subject}
                  onChange={(e) => setFeedback({ ...feedback, email_subject: e.target.value })}
                  className="w-full rounded-lg border border-slate-200 px-3 py-2 text-sm"
                />
              </div>

              <div className="border border-slate-200 rounded-xl p-5 bg-white">
                <div
                  className="text-sm"
                  dangerouslySetInnerHTML={{ __html: feedback.email_html }}
                />
              </div>

              <div className="flex flex-wrap items-center justify-between gap-3 pt-2 border-t border-slate-100">
                <label className="inline-flex items-center gap-2 text-xs font-medium text-slate-800 cursor-pointer">
                  <input
                    type="checkbox"
                    checked={feedback.approved}
                    onChange={(e) => setFeedback({ ...feedback, approved: e.target.checked })}
                    className="rounded accent-blue-600"
                  />
                  I have reviewed and approved this feedback for sending
                </label>

                <div className="flex flex-wrap items-center gap-2">
                  <form
                    action={`/api/feedback/${roleId}/${score.resume_id}/pdf`}
                    method="post"
                    target="_blank"
                    onSubmit={(e) => {
                      e.preventDefault();
                      fetch(`/api/feedback/${roleId}/${score.resume_id}/pdf`, {
                        method: 'POST',
                        headers: { 'Content-Type': 'application/json' },
                        body: JSON.stringify({ outcome }),
                      })
                        .then((r) => r.blob())
                        .then((blob) => {
                          const url = URL.createObjectURL(blob);
                          const a = document.createElement('a');
                          a.href = url;
                          a.download = `feedback-${score.resume_id}.pdf`;
                          a.click();
                        });
                    }}
                  >
                    <button
                      type="submit"
                      className="inline-flex items-center gap-1.5 text-xs font-medium px-3 py-2 rounded-lg border border-slate-200 hover:bg-slate-50 text-slate-700"
                    >
                      <Download className="w-3.5 h-3.5" /> PDF Attachment
                    </button>
                  </form>

                  <input
                    value={testRecipient}
                    onChange={(e) => setTestRecipient(e.target.value)}
                    placeholder="Team test email"
                    className="text-xs rounded-lg border border-slate-200 px-2.5 py-2 w-52"
                  />
                  <button
                    onClick={handleSendTest}
                    disabled={!feedback.approved}
                    className="inline-flex items-center gap-1.5 text-xs font-medium px-3.5 py-2 rounded-lg bg-blue-600 hover:bg-blue-700 disabled:bg-slate-300 text-white"
                  >
                    <Send className="w-3.5 h-3.5" /> Send Test
                  </button>
                </div>
              </div>

              {sendStatus && (
                <div className="flex items-center gap-2 text-xs text-blue-800 bg-blue-50 border border-blue-200 rounded-lg p-3">
                  <AlertTriangle className="w-4 h-4 text-blue-600" />
                  {sendStatus}
                </div>
              )}
            </div>
          )}
        </div>
      )}
    </div>
  );
};
