import React, { useState } from 'react';
import {
  Upload,
  SlidersHorizontal,
  ShieldCheck,
  Mail,
  Download,
  Sparkles,
  Play,
  Flag,
  CheckCircle2,
} from 'lucide-react';
import type { CandidateScore, Resume, RoleCriteria } from '../types';

interface Props {
  role: RoleCriteria | null;
  resumes: Resume[];
  scores: CandidateScore[];
  elapsedMs: number | null;
  calibrationNote: string;
  loading: boolean;
  onLoadSynthetic: () => Promise<void>;
  onUploadFiles: (files: FileList) => Promise<void>;
  onRunScoring: () => Promise<void>;
  onReweight: (updatedRole: RoleCriteria) => Promise<void>;
  onSelectCandidate: (score: CandidateScore) => void;
  onOpenCalibration: () => void;
  onOpenBiasAudit: () => void;
  onOpenBulkFeedback: () => void;
}

const FIT_BAR_COLOR: Record<string, string> = {
  Strong: 'bg-green-600',
  Good: 'bg-amber-500',
  Developing: 'bg-red-500',
};

const FIT_TEXT_COLOR: Record<string, string> = {
  Strong: 'text-green-700 bg-green-50 border-green-200',
  Good: 'text-amber-700 bg-amber-50 border-amber-200',
  Developing: 'text-red-700 bg-red-50 border-red-200',
};

export const ShortlistDashboard: React.FC<Props> = ({
  role,
  resumes,
  scores,
  elapsedMs,
  calibrationNote,
  loading,
  onLoadSynthetic,
  onUploadFiles,
  onRunScoring,
  onReweight,
  onSelectCandidate,
  onOpenCalibration,
  onOpenBiasAudit,
  onOpenBulkFeedback,
}) => {
  const [filter, setFilter] = useState<'all' | 'shortlisted' | 'hidden_gem' | 'flagged'>('all');
  const [localRole, setLocalRole] = useState<RoleCriteria | null>(role);

  React.useEffect(() => {
    setLocalRole(role);
  }, [role]);

  const resumesById = React.useMemo(() => {
    const map: Record<string, Resume> = {};
    resumes.forEach((r) => (map[r.id] = r));
    return map;
  }, [resumes]);

  const shortlistedCount = scores.filter((s) => s.decision === 'shortlisted').length;
  const hiddenGemCount = scores.filter((s) => s.badges.includes('Hidden gem')).length;
  const flaggedCount = scores.filter((s) => s.red_flags.length > 0).length;

  const filteredScores = scores.filter((s) => {
    if (filter === 'shortlisted') return s.decision === 'shortlisted';
    if (filter === 'hidden_gem') return s.badges.includes('Hidden gem');
    if (filter === 'flagged') return s.red_flags.length > 0;
    return true;
  });

  const handleSliderChange = (criterionId: string, weight: number) => {
    if (!localRole) return;
    setLocalRole({
      ...localRole,
      criteria: localRole.criteria.map((c) => (c.id === criterionId ? { ...c, weight } : c)),
    });
  };

  return (
    <div className="space-y-6">
      {/* Top Batch Action Bar */}
      <div className="bg-white border border-slate-200 rounded-xl p-5 shadow-sm flex flex-wrap items-center justify-between gap-4">
        <div className="flex flex-wrap items-center gap-3">
          <label className="cursor-pointer inline-flex items-center gap-2 text-xs font-medium px-3.5 py-2.5 rounded-lg border border-slate-200 hover:border-blue-400 hover:bg-blue-50/40 text-slate-700 transition">
            <Upload className="w-4 h-4 text-blue-600" />
            Upload Batch (PDF / DOCX / ZIP)
            <input
              type="file"
              multiple
              accept=".pdf,.docx,.txt,.md,.zip"
              className="hidden"
              onChange={(e) => e.target.files && onUploadFiles(e.target.files)}
            />
          </label>

          <button
            onClick={onLoadSynthetic}
            disabled={loading}
            className="inline-flex items-center gap-2 text-xs font-medium px-3.5 py-2.5 rounded-lg border border-blue-200 bg-blue-50 text-blue-700 hover:bg-blue-100 transition"
          >
            <Sparkles className="w-4 h-4" />
            Load 35 Synthetic Resumes
          </button>

          <button
            onClick={onRunScoring}
            disabled={loading || !role || resumes.length === 0}
            className="inline-flex items-center gap-2 text-xs font-medium px-4 py-2.5 rounded-lg bg-blue-600 hover:bg-blue-700 disabled:bg-slate-300 text-white transition"
          >
            <Play className="w-4 h-4" />
            {loading ? 'Screening...' : `Screen ${resumes.length} Resumes`}
          </button>
        </div>

        <div className="flex flex-wrap items-center gap-2">
          {elapsedMs !== null && (
            <span className="text-xs text-slate-500 bg-slate-100 px-2.5 py-1.5 rounded-lg">
              Measured: {(elapsedMs / 1000).toFixed(2)}s for {scores.length} resumes
            </span>
          )}
          <button
            onClick={onOpenCalibration}
            disabled={scores.length === 0}
            className="inline-flex items-center gap-1.5 text-xs font-medium px-3 py-2 rounded-lg border border-slate-200 hover:bg-slate-50 disabled:opacity-40 text-slate-700"
          >
            <SlidersHorizontal className="w-3.5 h-3.5 text-blue-600" />
            Calibrate (3-5)
          </button>
          <button
            onClick={onOpenBiasAudit}
            disabled={scores.length === 0}
            className="inline-flex items-center gap-1.5 text-xs font-medium px-3 py-2 rounded-lg border border-slate-200 hover:bg-slate-50 disabled:opacity-40 text-slate-700"
          >
            <ShieldCheck className="w-3.5 h-3.5 text-blue-600" />
            Bias Audit
          </button>
          <button
            onClick={onOpenBulkFeedback}
            disabled={scores.length === 0}
            className="inline-flex items-center gap-1.5 text-xs font-medium px-3 py-2 rounded-lg border border-slate-200 hover:bg-slate-50 disabled:opacity-40 text-slate-700"
          >
            <Mail className="w-3.5 h-3.5 text-blue-600" />
            Feedback Queue
          </button>
          {role && scores.length > 0 && (
            <a
              href={`/api/export/${role.role_id}/csv`}
              className="inline-flex items-center gap-1.5 text-xs font-medium px-3 py-2 rounded-lg border border-slate-200 hover:bg-slate-50 text-slate-700"
            >
              <Download className="w-3.5 h-3.5 text-blue-600" />
              CSV
            </a>
          )}
        </div>
      </div>

      {loading && (
        <div className="w-full bg-slate-200 rounded-full h-1.5 overflow-hidden">
          <div className="bg-blue-600 h-1.5 w-2/3 animate-pulse rounded-full" />
        </div>
      )}

      {calibrationNote && (
        <div className="bg-blue-50 border border-blue-200 rounded-xl px-4 py-3 text-xs text-blue-900">
          <strong>Calibration active:</strong> {calibrationNote}
        </div>
      )}

      {/* Summary Cards */}
      <div className="grid grid-cols-2 lg:grid-cols-4 gap-4">
        {[
          { label: 'Total Candidates', value: scores.length, key: 'all' as const },
          { label: 'Shortlisted', value: shortlistedCount, key: 'shortlisted' as const },
          { label: 'Hidden Gems', value: hiddenGemCount, key: 'hidden_gem' as const },
          { label: 'Interview Flags', value: flaggedCount, key: 'flagged' as const },
        ].map((card) => (
          <button
            key={card.key}
            onClick={() => setFilter(card.key)}
            className={`text-left bg-white rounded-xl p-4 border transition shadow-sm ${
              filter === card.key ? 'border-blue-600 ring-2 ring-blue-500/10' : 'border-slate-200 hover:border-slate-300'
            }`}
          >
            <div className="text-xs font-medium text-slate-500">{card.label}</div>
            <div className="text-2xl font-bold text-slate-900 mt-1">{card.value}</div>
          </button>
        ))}
      </div>

      {/* Main Content: Ranked Table + Live Weight Sliders */}
      <div className="grid grid-cols-1 lg:grid-cols-12 gap-6">
        <div className="lg:col-span-9 bg-white border border-slate-200 rounded-xl shadow-sm overflow-hidden">
          {filteredScores.length === 0 ? (
            <div className="p-12 text-center">
              <p className="text-sm font-medium text-slate-700">No candidates to display yet</p>
              <p className="text-xs text-slate-500 mt-1">
                Load the 35 synthetic resumes or upload your own batch, then click Screen.
              </p>
            </div>
          ) : (
            <div className="overflow-x-auto">
              <table className="w-full text-left text-xs">
                <thead className="bg-slate-50 border-b border-slate-200 text-slate-500 uppercase tracking-wider">
                  <tr>
                    <th className="py-3 px-4">#</th>
                    <th className="py-3 px-4">Candidate</th>
                    <th className="py-3 px-4">Fit Band</th>
                    <th className="py-3 px-4">Top Verified Reasons</th>
                    <th className="py-3 px-4">India Details</th>
                    <th className="py-3 px-4">Badges</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-slate-100">
                  {filteredScores.map((s, idx) => {
                    const res = resumesById[s.resume_id];
                    return (
                      <tr
                        key={s.resume_id}
                        onClick={() => onSelectCandidate(s)}
                        className="hover:bg-blue-50/40 cursor-pointer transition"
                      >
                        <td className="py-3.5 px-4 font-semibold text-slate-500">{idx + 1}</td>
                        <td className="py-3.5 px-4">
                          <div className="font-semibold text-slate-900 text-sm">{s.candidate_name}</div>
                          <div className="text-[11px] text-slate-500 mt-0.5">
                            {res?.skills.slice(0, 4).join(', ')}
                          </div>
                        </td>
                        <td className="py-3.5 px-4 w-40">
                          <div className="flex items-center justify-between mb-1">
                            <span
                              className={`text-[11px] font-semibold px-2 py-0.5 rounded-full border ${
                                FIT_TEXT_COLOR[s.fit_band]
                              }`}
                            >
                              {s.fit_band}
                            </span>
                            <span className="font-bold text-slate-800">{s.total.toFixed(0)}</span>
                          </div>
                          <div className="w-full bg-slate-100 h-1.5 rounded-full overflow-hidden">
                            <div
                              className={`h-1.5 rounded-full ${FIT_BAR_COLOR[s.fit_band]}`}
                              style={{ width: `${Math.min(100, s.total)}%` }}
                            />
                          </div>
                        </td>
                        <td className="py-3.5 px-4 max-w-xs">
                          <ul className="space-y-0.5 text-slate-600">
                            {s.top_reasons.slice(0, 3).map((r, i) => (
                              <li key={i} className="truncate">
                                • {r}
                              </li>
                            ))}
                          </ul>
                        </td>
                        <td className="py-3.5 px-4 text-slate-600 whitespace-nowrap">
                          {res ? (
                            <div className="space-y-0.5">
                              <div>NP: {res.notice_period}</div>
                              <div className="text-[11px] text-slate-500">
                                {res.ctc} · {res.location}
                              </div>
                            </div>
                          ) : (
                            '—'
                          )}
                        </td>
                        <td className="py-3.5 px-4">
                          <div className="flex flex-wrap gap-1">
                            {s.decision === 'shortlisted' && (
                              <span className="inline-flex items-center gap-1 text-[11px] font-medium px-2 py-0.5 rounded-full bg-blue-600 text-white">
                                <CheckCircle2 className="w-3 h-3" /> Shortlisted
                              </span>
                            )}
                            {s.badges.includes('Hidden gem') && (
                              <span className="inline-flex items-center gap-1 text-[11px] font-medium px-2 py-0.5 rounded-full bg-blue-50 text-blue-700 border border-blue-200">
                                <Sparkles className="w-3 h-3" /> Hidden gem
                              </span>
                            )}
                            {s.red_flags.length > 0 && (
                              <span className="inline-flex items-center gap-1 text-[11px] font-medium px-2 py-0.5 rounded-full bg-slate-100 text-slate-700 border border-slate-200">
                                <Flag className="w-3 h-3" /> Flag
                              </span>
                            )}
                          </div>
                        </td>
                      </tr>
                    );
                  })}
                </tbody>
              </table>
            </div>
          )}
        </div>

        {/* Right Sidebar: Live Weight Sliders */}
        <div className="lg:col-span-3 bg-white border border-slate-200 rounded-xl p-5 shadow-sm h-fit">
          <h3 className="text-sm font-semibold text-slate-900">Live Weight Sliders</h3>
          <p className="text-xs text-slate-500 mt-0.5 mb-4">
            Adjust criterion importance and recompute rankings instantly.
          </p>

          {!localRole ? (
            <p className="text-xs text-slate-400">Set up a role first.</p>
          ) : (
            <div className="space-y-3.5">
              {localRole.criteria
                .filter((c) => c.tier !== 'deal_breaker')
                .map((c) => (
                  <div key={c.id}>
                    <div className="flex justify-between text-xs mb-1">
                      <span className="text-slate-700 font-medium truncate pr-2">{c.name}</span>
                      <span className="text-blue-600 font-semibold">{c.weight.toFixed(1)}</span>
                    </div>
                    <input
                      type="range"
                      min="0"
                      max="3"
                      step="0.5"
                      value={c.weight}
                      onChange={(e) => handleSliderChange(c.id, parseFloat(e.target.value))}
                      className="w-full accent-blue-600"
                    />
                  </div>
                ))}

              <button
                onClick={() => localRole && onReweight(localRole)}
                disabled={loading || scores.length === 0}
                className="w-full mt-2 bg-blue-600 hover:bg-blue-700 disabled:bg-slate-300 text-white text-xs font-medium py-2.5 rounded-lg transition"
              >
                Recompute Ranking
              </button>
            </div>
          )}
        </div>
      </div>
    </div>
  );
};
