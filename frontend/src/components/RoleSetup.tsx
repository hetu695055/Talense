import React, { useState } from 'react';
import { Sparkles, ArrowRight, Plus, Trash2, FileText } from 'lucide-react';
import type { Criterion, CriterionTier, RoleCriteria, SampleJD } from '../types';

interface Props {
  sampleJDs: SampleJD[];
  role: RoleCriteria | null;
  onParseJD: (jdText: string) => Promise<void>;
  onUpdateRole: (role: RoleCriteria) => void;
  onNext: () => void;
  loading: boolean;
}

const TIER_LABELS: Record<CriterionTier, string> = {
  must_have: 'Must-have',
  nice_to_have: 'Nice-to-have',
  deal_breaker: 'Deal-breaker',
};

export const RoleSetup: React.FC<Props> = ({
  sampleJDs,
  role,
  onParseJD,
  onUpdateRole,
  onNext,
  loading,
}) => {
  const [jdInput, setJdInput] = useState(
    role?.jd_text || sampleJDs[0]?.jd_text || '',
  );

  const handleSelectSample = (id: string) => {
    const found = sampleJDs.find((s) => s.id === id);
    if (found) setJdInput(found.jd_text);
  };

  const handleFileUpload = async (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (!file) return;
    const text = await file.text();
    setJdInput(text);
  };

  const updateCriterion = (id: string, patch: Partial<Criterion>) => {
    if (!role) return;
    onUpdateRole({
      ...role,
      criteria: role.criteria.map((c) => (c.id === id ? { ...c, ...patch } : c)),
    });
  };

  const removeCriterion = (id: string) => {
    if (!role) return;
    onUpdateRole({
      ...role,
      criteria: role.criteria.filter((c) => c.id !== id),
    });
  };

  const addCriterion = () => {
    if (!role) return;
    const nextId = `c-${Date.now().toString().slice(-4)}`;
    onUpdateRole({
      ...role,
      criteria: [
        ...role.criteria,
        {
          id: nextId,
          name: 'New evaluation criterion',
          tier: 'must_have',
          weight: 1.5,
          keywords: [],
        },
      ],
    });
  };

  return (
    <div className="grid grid-cols-1 lg:grid-cols-12 gap-6">
      {/* Left: JD Input */}
      <div className="lg:col-span-5 bg-white border border-slate-200 rounded-xl p-6 shadow-sm flex flex-col">
        <div className="flex items-center justify-between mb-4">
          <div>
            <h2 className="text-base font-semibold text-slate-900">1. Job Description Input</h2>
            <p className="text-xs text-slate-500 mt-0.5">
              Paste a JD, upload a text file, or load a sample role.
            </p>
          </div>
          <label className="cursor-pointer inline-flex items-center gap-1.5 text-xs font-medium text-blue-600 hover:text-blue-700 bg-blue-50 px-2.5 py-1.5 rounded-lg">
            <FileText className="w-3.5 h-3.5" />
            Upload .txt
            <input type="file" accept=".txt,.md" className="hidden" onChange={handleFileUpload} />
          </label>
        </div>

        {sampleJDs.length > 0 && (
          <div className="flex flex-wrap gap-2 mb-3">
            {sampleJDs.map((s) => (
              <button
                key={s.id}
                onClick={() => handleSelectSample(s.id)}
                className="text-xs px-2.5 py-1 rounded-full border border-slate-200 bg-slate-50 hover:border-blue-300 hover:bg-blue-50 text-slate-700 transition"
              >
                Sample: {s.title.split('(')[0].trim()}
              </button>
            ))}
          </div>
        )}

        <textarea
          value={jdInput}
          onChange={(e) => setJdInput(e.target.value)}
          rows={15}
          placeholder="Paste the Job Description here..."
          className="w-full flex-1 rounded-lg border border-slate-200 p-3.5 text-sm text-slate-800 focus:outline-none focus:ring-2 focus:ring-blue-500/20 focus:border-blue-500 resize-none"
        />

        <button
          onClick={() => onParseJD(jdInput)}
          disabled={loading || !jdInput.trim()}
          className="mt-4 w-full inline-flex items-center justify-center gap-2 bg-blue-600 hover:bg-blue-700 disabled:bg-slate-300 text-white text-sm font-medium py-2.5 px-4 rounded-lg transition"
        >
          <Sparkles className="w-4 h-4" />
          {loading ? 'Extracting Criteria...' : 'Extract Criteria & Weights'}
        </button>
      </div>

      {/* Right: Auto-extracted Criteria Chips */}
      <div className="lg:col-span-7 bg-white border border-slate-200 rounded-xl p-6 shadow-sm flex flex-col">
        <div className="flex items-center justify-between mb-4">
          <div>
            <h2 className="text-base font-semibold text-slate-900">
              {role ? role.title : 'Extracted Evaluation Criteria'}
            </h2>
            <p className="text-xs text-slate-500 mt-0.5">
              {role
                ? `${role.location} · ${role.experience_level} · Recruiter stays in control of all weights`
                : 'Click "Extract Criteria & Weights" to structure the role.'}
            </p>
          </div>
          {role && (
            <button
              onClick={addCriterion}
              className="inline-flex items-center gap-1 text-xs font-medium text-blue-600 hover:bg-blue-50 px-2.5 py-1.5 rounded-lg border border-blue-200"
            >
              <Plus className="w-3.5 h-3.5" /> Add Criterion
            </button>
          )}
        </div>

        {!role ? (
          <div className="flex-1 flex items-center justify-center border border-dashed border-slate-200 rounded-lg p-10 text-center">
            <div className="max-w-sm">
              <p className="text-sm font-medium text-slate-700">No criteria extracted yet</p>
              <p className="text-xs text-slate-500 mt-1">
                Extract criteria from the JD on the left to customize must-haves, nice-to-haves, and deal-breakers.
              </p>
            </div>
          </div>
        ) : (
          <div className="space-y-3 flex-1 overflow-y-auto max-h-[470px] pr-1">
            {role.criteria.map((c) => (
              <div
                key={c.id}
                className="border border-slate-200 rounded-lg p-3.5 bg-slate-50/50 hover:bg-white transition"
              >
                <div className="flex items-start justify-between gap-3">
                  <input
                    value={c.name}
                    onChange={(e) => updateCriterion(c.id, { name: e.target.value })}
                    className="flex-1 text-sm font-medium text-slate-900 bg-transparent border-b border-transparent focus:border-blue-400 focus:outline-none pb-0.5"
                  />
                  <select
                    value={c.tier}
                    onChange={(e) =>
                      updateCriterion(c.id, { tier: e.target.value as CriterionTier })
                    }
                    className="text-xs font-medium rounded-md border border-slate-200 bg-white px-2 py-1 text-slate-700 focus:outline-none focus:border-blue-500"
                  >
                    {Object.entries(TIER_LABELS).map(([k, lbl]) => (
                      <option key={k} value={k}>
                        {lbl}
                      </option>
                    ))}
                  </select>
                  <button
                    onClick={() => removeCriterion(c.id)}
                    className="text-slate-400 hover:text-slate-600 p-1"
                    title="Remove criterion"
                  >
                    <Trash2 className="w-4 h-4" />
                  </button>
                </div>

                <div className="mt-2.5 flex flex-wrap items-center justify-between gap-3">
                  <div className="flex flex-wrap gap-1.5">
                    {c.keywords.map((kw, i) => (
                      <span
                        key={i}
                        className="text-[11px] px-2 py-0.5 rounded-md bg-blue-50 text-blue-700 border border-blue-100"
                      >
                        {kw}
                      </span>
                    ))}
                  </div>
                  <div className="flex items-center gap-2 ml-auto">
                    <span className="text-xs text-slate-500">Weight: {c.weight.toFixed(1)}</span>
                    <input
                      type="range"
                      min="0.5"
                      max="3"
                      step="0.5"
                      value={c.weight}
                      onChange={(e) =>
                        updateCriterion(c.id, { weight: parseFloat(e.target.value) })
                      }
                      className="w-24 accent-blue-600"
                    />
                  </div>
                </div>
              </div>
            ))}
          </div>
        )}

        {role && (
          <div className="mt-4 pt-4 border-t border-slate-100 flex justify-end">
            <button
              onClick={onNext}
              className="inline-flex items-center gap-2 bg-blue-600 hover:bg-blue-700 text-white text-sm font-medium px-5 py-2.5 rounded-lg transition"
            >
              Continue to Shortlist Dashboard
              <ArrowRight className="w-4 h-4" />
            </button>
          </div>
        )}
      </div>
    </div>
  );
};
