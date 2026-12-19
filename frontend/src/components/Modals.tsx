import React, { useState } from 'react';
import { X, ThumbsUp, ThumbsDown, ShieldCheck, Send, CheckCircle2 } from 'lucide-react';
import type {
  BiasAuditResult,
  CalibrationSample,
  CandidateScore,
  FeedbackReport,
} from '../types';
import { api } from '../api';

/* --- Calibration Slide-Over Panel --- */
interface CalibrationPanelProps {
  open: boolean;
  onClose: () => void;
  scores: CandidateScore[];
  onApply: (samples: CalibrationSample[]) => Promise<void>;
  loading: boolean;
}

export const CalibrationPanel: React.FC<CalibrationPanelProps> = ({
  open,
  onClose,
  scores,
  onApply,
  loading,
}) => {
  const [votes, setVotes] = useState<Record<string, 'up' | 'down'>>({});
  const [notes, setNotes] = useState<Record<string, string>>({});

  if (!open) return null;

  // Pick 5 diverse samples: top, upper-mid, hidden-gem if any, mid, lower
  const diverse: CandidateScore[] = [];
  if (scores.length > 0) {
    const idxs = [
      0,
      Math.floor(scores.length * 0.25),
      Math.floor(scores.length * 0.5),
      Math.floor(scores.length * 0.75),
      scores.length - 1,
    ];
    const seen = new Set<string>();
    for (const i of idxs) {
      const item = scores[i];
      if (item && !seen.has(item.resume_id)) {
        diverse.push(item);
        seen.add(item.resume_id);
      }
    }
    const gem = scores.find((s) => s.badges.includes('Hidden gem') && !seen.has(s.resume_id));
    if (gem && diverse.length >= 4) diverse[2] = gem;
  }

  const samples: CalibrationSample[] = Object.entries(votes).map(([resume_id, vote]) => ({
    resume_id,
    vote,
    note: notes[resume_id] || '',
  }));

  return (
    <div className="fixed inset-0 z-40 flex justify-end bg-slate-900/30 backdrop-blur-[1px]">
      <div className="w-full max-w-lg bg-white h-full shadow-2xl border-l border-slate-200 flex flex-col">
        <div className="px-6 py-4 border-b border-slate-200 flex items-center justify-between">
          <div>
            <h3 className="text-base font-semibold text-slate-900">Recruiter Calibration</h3>
            <p className="text-xs text-slate-500">
              Rate 3–5 diverse sample profiles to adapt weights and re-rank the batch.
            </p>
          </div>
          <button onClick={onClose} className="p-1.5 text-slate-400 hover:text-slate-700 rounded-lg">
            <X className="w-5 h-5" />
          </button>
        </div>

        <div className="flex-1 overflow-y-auto p-6 space-y-4">
          {diverse.map((c) => {
            const v = votes[c.resume_id];
            return (
              <div key={c.resume_id} className="border border-slate-200 rounded-xl p-4 bg-slate-50/50">
                <div className="flex items-start justify-between gap-3">
                  <div>
                    <div className="flex items-center gap-2">
                      <span className="text-sm font-semibold text-slate-900">{c.candidate_name}</span>
                      <span className="text-xs text-slate-500">Score {c.total.toFixed(0)}</span>
                      {c.badges.includes('Hidden gem') && (
                        <span className="text-[11px] px-2 py-0.5 rounded-full bg-blue-50 text-blue-700 border border-blue-200 font-medium">
                          Hidden gem
                        </span>
                      )}
                    </div>
                    <p className="text-xs text-slate-600 mt-1">
                      {c.top_reasons.slice(0, 2).join(' · ')}
                    </p>
                  </div>
                  <div className="flex items-center gap-1.5">
                    <button
                      onClick={() => setVotes({ ...votes, [c.resume_id]: 'up' })}
                      className={`p-2 rounded-lg border transition ${
                        v === 'up'
                          ? 'bg-blue-600 text-white border-blue-600'
                          : 'bg-white text-slate-600 border-slate-200 hover:border-blue-400'
                      }`}
                      title="Thumbs up"
                    >
                      <ThumbsUp className="w-4 h-4" />
                    </button>
                    <button
                      onClick={() => setVotes({ ...votes, [c.resume_id]: 'down' })}
                      className={`p-2 rounded-lg border transition ${
                        v === 'down'
                          ? 'bg-slate-800 text-white border-slate-800'
                          : 'bg-white text-slate-600 border-slate-200 hover:border-slate-400'
                      }`}
                      title="Thumbs down"
                    >
                      <ThumbsDown className="w-4 h-4" />
                    </button>
                  </div>
                </div>
                <input
                  value={notes[c.resume_id] || ''}
                  onChange={(e) => setNotes({ ...notes, [c.resume_id]: e.target.value })}
                  placeholder="Optional recruiter preference note (e.g. 'prefer shipped systems over buzzwords')"
                  className="mt-3 w-full text-xs rounded-lg border border-slate-200 bg-white px-3 py-1.5 focus:outline-none focus:border-blue-500"
                />
              </div>
            );
          })}
        </div>

        <div className="px-6 py-4 border-t border-slate-200 flex items-center justify-between bg-slate-50">
          <span className="text-xs text-slate-500">{samples.length} samples rated</span>
          <button
            onClick={() => onApply(samples)}
            disabled={loading || samples.length === 0}
            className="bg-blue-600 hover:bg-blue-700 disabled:bg-slate-300 text-white text-sm font-medium px-4 py-2 rounded-lg transition"
          >
            {loading ? 'Recomputing...' : 'Apply Calibration & Re-rank'}
          </button>
        </div>
      </div>
    </div>
  );
};

/* --- Bias Audit Modal --- */
interface BiasAuditModalProps {
  open: boolean;
  onClose: () => void;
  audit: BiasAuditResult | null;
  loading: boolean;
}

export const BiasAuditModal: React.FC<BiasAuditModalProps> = ({ open, onClose, audit, loading }) => {
  if (!open) return null;
  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center bg-slate-900/40 p-4">
      <div className="bg-white rounded-2xl border border-slate-200 shadow-2xl max-w-3xl w-full max-h-[85vh] flex flex-col">
        <div className="px-6 py-4 border-b border-slate-200 flex items-center justify-between">
          <div className="flex items-center gap-2">
            <ShieldCheck className="w-5 h-5 text-blue-600" />
            <div>
              <h3 className="text-base font-semibold text-slate-900">Anonymized vs. Original Bias Audit</h3>
              <p className="text-xs text-slate-500">
                Compares candidate rankings after stripping names, emails, and locations.
              </p>
            </div>
          </div>
          <button onClick={onClose} className="p-1.5 text-slate-400 hover:text-slate-700 rounded-lg">
            <X className="w-5 h-5" />
          </button>
        </div>

        <div className="p-6 overflow-y-auto flex-1">
          {loading || !audit ? (
            <div className="py-12 text-center text-sm text-slate-500">Running anonymized re-scoring...</div>
          ) : (
            <div className="space-y-5">
              <div className="grid grid-cols-3 gap-4">
                <div className="rounded-xl border border-slate-200 p-4 bg-slate-50">
                  <div className="text-xs text-slate-500">Mean Abs Rank Shift</div>
                  <div className="text-xl font-bold text-slate-900 mt-1">{audit.mean_abs_rank_shift}</div>
                </div>
                <div className="rounded-xl border border-slate-200 p-4 bg-slate-50">
                  <div className="text-xs text-slate-500">Max Rank Shift</div>
                  <div className="text-xl font-bold text-slate-900 mt-1">{audit.max_rank_shift}</div>
                </div>
                <div className="rounded-xl border border-slate-200 p-4 bg-slate-50">
                  <div className="text-xs text-slate-500">Flagged Discrepancies (&ge;3)</div>
                  <div className="text-xl font-bold text-slate-900 mt-1">{audit.flagged_discrepancies.length}</div>
                </div>
              </div>

              <table className="w-full text-left text-xs">
                <thead>
                  <tr className="border-b border-slate-200 text-slate-500">
                    <th className="py-2 pr-3">Candidate</th>
                    <th className="py-2 pr-3">Original Rank</th>
                    <th className="py-2 pr-3">Anonymized Rank</th>
                    <th className="py-2 pr-3">Delta</th>
                    <th className="py-2">Score Diff</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-slate-100">
                  {audit.rows.map((r) => (
                    <tr key={r.resume_id}>
                      <td className="py-2.5 pr-3 font-medium text-slate-900">{r.candidate_name}</td>
                      <td className="py-2.5 pr-3">#{r.original_rank}</td>
                      <td className="py-2.5 pr-3">#{r.anonymized_rank}</td>
                      <td className="py-2.5 pr-3 font-medium text-slate-700">
                        {r.rank_delta === 0 ? '0' : r.rank_delta > 0 ? `+${r.rank_delta}` : r.rank_delta}
                      </td>
                      <td className="py-2.5 text-slate-600">
                        {r.original_score.toFixed(1)} vs {r.anonymized_score.toFixed(1)}
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}
        </div>
      </div>
    </div>
  );
};

/* --- Bulk Feedback Approval Modal --- */
interface BulkFeedbackModalProps {
  open: boolean;
  onClose: () => void;
  roleId: string;
  scores: CandidateScore[];
}

export const BulkFeedbackModal: React.FC<BulkFeedbackModalProps> = ({
  open,
  onClose,
  roleId,
  scores,
}) => {
  const [recipient, setRecipient] = useState('team-demo-inbox@example.com');
  const [drafts, setDrafts] = useState<Record<string, FeedbackReport>>({});
  const [approvedIds, setApprovedIds] = useState<Record<string, boolean>>({});
  const [statusMsg, setStatusMsg] = useState('');
  const [loading, setLoading] = useState(false);

  if (!open) return null;

  const topCandidates = scores.slice(0, 6);

  const loadDraft = async (c: CandidateScore) => {
    const rep = await api.getFeedbackDraft(roleId, c.resume_id);
    setDrafts((prev) => ({ ...prev, [c.resume_id]: rep }));
  };

  const handleSendTestApproved = async () => {
    setLoading(true);
    setStatusMsg('');
    try {
      let sent = 0;
      for (const c of topCandidates) {
        if (!approvedIds[c.resume_id]) continue;
        const rep = drafts[c.resume_id] || (await api.getFeedbackDraft(roleId, c.resume_id));
        await api.sendTestEmail(roleId, recipient, { ...rep, approved: true });
        sent += 1;
      }
      setStatusMsg(
        sent > 0
          ? `Logged test send for ${sent} human-approved feedback report(s) to ${recipient}.`
          : 'Approve at least one candidate first. Nothing is sent automatically.',
      );
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center bg-slate-900/40 p-4">
      <div className="bg-white rounded-2xl border border-slate-200 shadow-2xl max-w-2xl w-full max-h-[85vh] flex flex-col">
        <div className="px-6 py-4 border-b border-slate-200 flex items-center justify-between">
          <div>
            <h3 className="text-base font-semibold text-slate-900">Human-Approved Feedback Queue</h3>
            <p className="text-xs text-slate-500">
              Review and approve drafts individually. Demo sends only to your team test inbox.
            </p>
          </div>
          <button onClick={onClose} className="p-1.5 text-slate-400 hover:text-slate-700 rounded-lg">
            <X className="w-5 h-5" />
          </button>
        </div>

        <div className="p-6 overflow-y-auto space-y-3 flex-1">
          <div>
            <label className="block text-xs font-medium text-slate-700 mb-1">
              Team Test Inbox (Demo Safe Send)
            </label>
            <input
              value={recipient}
              onChange={(e) => setRecipient(e.target.value)}
              className="w-full rounded-lg border border-slate-200 px-3 py-2 text-sm focus:outline-none focus:border-blue-500"
            />
          </div>

          {topCandidates.map((c) => {
            const approved = !!approvedIds[c.resume_id];
            const draft = drafts[c.resume_id];
            return (
              <div key={c.resume_id} className="border border-slate-200 rounded-xl p-3.5 bg-slate-50/50">
                <div className="flex items-center justify-between">
                  <div>
                    <span className="text-sm font-semibold text-slate-900">{c.candidate_name}</span>
                    <span className="ml-2 text-xs text-slate-500">
                      ({c.decision.replace('_', ' ')} · {c.fit_band} fit)
                    </span>
                  </div>
                  <div className="flex items-center gap-2">
                    <button
                      onClick={() => loadDraft(c)}
                      className="text-xs text-blue-600 hover:underline"
                    >
                      {draft ? 'Loaded' : 'Preview'}
                    </button>
                    <button
                      onClick={() =>
                        setApprovedIds((prev) => ({ ...prev, [c.resume_id]: !approved }))
                      }
                      className={`inline-flex items-center gap-1 text-xs font-medium px-2.5 py-1 rounded-lg border ${
                        approved
                          ? 'bg-blue-600 text-white border-blue-600'
                          : 'bg-white text-slate-700 border-slate-200'
                      }`}
                    >
                      <CheckCircle2 className="w-3.5 h-3.5" />
                      {approved ? 'Approved' : 'Approve'}
                    </button>
                  </div>
                </div>
                {draft && (
                  <p className="mt-2 text-xs text-slate-600 bg-white border border-slate-200 rounded-lg p-2.5">
                    <strong>Subject:</strong> {draft.email_subject} · <strong>Next step:</strong> {draft.next_step}
                  </p>
                )}
              </div>
            );
          })}

          {statusMsg && (
            <div className="text-xs text-blue-800 bg-blue-50 border border-blue-200 rounded-lg p-3">
              {statusMsg}
            </div>
          )}
        </div>

        <div className="px-6 py-4 border-t border-slate-200 flex justify-end gap-2 bg-slate-50">
          <button
            onClick={handleSendTestApproved}
            disabled={loading}
            className="inline-flex items-center gap-2 bg-blue-600 hover:bg-blue-700 text-white text-sm font-medium px-4 py-2 rounded-lg"
          >
            <Send className="w-4 h-4" />
            {loading ? 'Sending Test...' : 'Send Test for Approved'}
          </button>
        </div>
      </div>
    </div>
  );
};
