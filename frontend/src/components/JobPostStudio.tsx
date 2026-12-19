import React, { useState } from 'react';
import { Copy, Check, AlertCircle, Sparkles, Globe } from 'lucide-react';
import { api } from '../api';
import type { JobPostResult, RoleCriteria } from '../types';

interface Props {
  role: RoleCriteria | null;
}

export const JobPostStudio: React.FC<Props> = ({ role }) => {
  const [jdText, setJdText] = useState(role?.jd_text || '');
  const [title, setTitle] = useState(role?.title || 'Full-Stack Product Engineer');
  const [roleType, setRoleType] = useState('tech');
  const [expBand, setExpBand] = useState('experienced');
  const [result, setResult] = useState<JobPostResult | null>(null);
  const [activeTab, setActiveTab] = useState('LinkedIn');
  const [copied, setCopied] = useState(false);
  const [loading, setLoading] = useState(false);

  const handleGenerate = async () => {
    setLoading(true);
    try {
      const res = await api.generateJobPost(jdText, title, roleType, expBand);
      setResult(res);
      const firstKey = Object.keys(res.platform_versions)[0];
      if (firstKey) setActiveTab(firstKey);
    } finally {
      setLoading(false);
    }
  };

  const handleCopy = (text: string) => {
    navigator.clipboard.writeText(text);
    setCopied(true);
    setTimeout(() => setCopied(false), 1800);
  };

  return (
    <div className="space-y-6">
      <div className="grid grid-cols-1 lg:grid-cols-12 gap-6">
        {/* Left: Input & Controls */}
        <div className="lg:col-span-5 bg-white border border-slate-200 rounded-xl p-6 shadow-sm space-y-4">
          <div>
            <h2 className="text-base font-semibold text-slate-900">Job Post Studio</h2>
            <p className="text-xs text-slate-500 mt-0.5">
              Bias-wording check, per-platform copy, and ranked recommendations from our curated India & global table.
            </p>
          </div>

          <div>
            <label className="block text-xs font-medium text-slate-700 mb-1">Role Title</label>
            <input
              value={title}
              onChange={(e) => setTitle(e.target.value)}
              className="w-full rounded-lg border border-slate-200 px-3 py-2 text-sm focus:outline-none focus:border-blue-500"
            />
          </div>

          <div className="grid grid-cols-2 gap-3">
            <div>
              <label className="block text-xs font-medium text-slate-700 mb-1">Role Category</label>
              <select
                value={roleType}
                onChange={(e) => setRoleType(e.target.value)}
                className="w-full rounded-lg border border-slate-200 px-3 py-2 text-sm bg-white"
              >
                <option value="tech">Tech / Engineering</option>
                <option value="product">Product / Data</option>
                <option value="startup">Startup Generalist</option>
                <option value="non-tech">Non-Tech / Ops</option>
              </select>
            </div>
            <div>
              <label className="block text-xs font-medium text-slate-700 mb-1">Experience Band</label>
              <select
                value={expBand}
                onChange={(e) => setExpBand(e.target.value)}
                className="w-full rounded-lg border border-slate-200 px-3 py-2 text-sm bg-white"
              >
                <option value="experienced">Experienced (1-10 yrs)</option>
                <option value="fresher">Fresher (0-1 yr)</option>
                <option value="internship">Internship</option>
              </select>
            </div>
          </div>

          <div>
            <label className="block text-xs font-medium text-slate-700 mb-1">Draft JD</label>
            <textarea
              value={jdText}
              onChange={(e) => setJdText(e.target.value)}
              rows={9}
              placeholder="Paste raw JD or notes (try words like 'rockstar' or 'manpower' to test bias check)..."
              className="w-full rounded-lg border border-slate-200 p-3 text-sm focus:outline-none focus:border-blue-500"
            />
          </div>

          <button
            onClick={handleGenerate}
            disabled={loading || !jdText.trim()}
            className="w-full inline-flex items-center justify-center gap-2 bg-blue-600 hover:bg-blue-700 disabled:bg-slate-300 text-white text-sm font-medium py-2.5 rounded-lg transition"
          >
            <Sparkles className="w-4 h-4" />
            {loading ? 'Generating...' : 'Generate Job Post & Platform Plan'}
          </button>
        </div>

        {/* Right: Bias Check + Per-Platform Tabs */}
        <div className="lg:col-span-7 bg-white border border-slate-200 rounded-xl p-6 shadow-sm flex flex-col">
          {!result ? (
            <div className="flex-1 flex items-center justify-center border border-dashed border-slate-200 rounded-lg p-12 text-center">
              <div>
                <Globe className="w-8 h-8 text-slate-300 mx-auto mb-2" />
                <p className="text-sm font-medium text-slate-700">Ready to generate platform-tailored posts</p>
                <p className="text-xs text-slate-500 mt-1">
                  All platform costs are labeled approximate from our curated reference table—never invented.
                </p>
              </div>
            </div>
          ) : (
            <div className="space-y-5">
              {/* Bias wording check */}
              <div className="rounded-lg border border-slate-200 bg-slate-50 p-3.5">
                <div className="flex items-center gap-2 text-xs font-semibold text-slate-800 mb-1.5">
                  <AlertCircle className="w-4 h-4 text-blue-600" />
                  Bias-Wording Check ({result.bias_findings.length} flagged)
                </div>
                {result.bias_findings.length === 0 ? (
                  <p className="text-xs text-slate-600">No exclusionary or gendered jargon detected.</p>
                ) : (
                  <ul className="space-y-1">
                    {result.bias_findings.map((f, i) => (
                      <li key={i} className="text-xs text-slate-700">
                        <span className="font-semibold">"{f.phrase}"</span> ({f.category}): {f.suggestion}
                      </li>
                    ))}
                  </ul>
                )}
              </div>

              {/* Per-platform versions */}
              <div>
                <div className="flex items-center justify-between mb-2">
                  <div className="flex flex-wrap gap-1.5">
                    {Object.keys(result.platform_versions).map((plat) => (
                      <button
                        key={plat}
                        onClick={() => setActiveTab(plat)}
                        className={`text-xs font-medium px-3 py-1.5 rounded-lg transition ${
                          activeTab === plat
                            ? 'bg-blue-600 text-white'
                            : 'bg-slate-100 text-slate-700 hover:bg-slate-200'
                        }`}
                      >
                        {plat}
                      </button>
                    ))}
                  </div>
                  <button
                    onClick={() => handleCopy(result.platform_versions[activeTab] || '')}
                    className="inline-flex items-center gap-1.5 text-xs font-medium text-blue-600 hover:bg-blue-50 px-2.5 py-1.5 rounded-lg border border-blue-200"
                  >
                    {copied ? <Check className="w-3.5 h-3.5" /> : <Copy className="w-3.5 h-3.5" />}
                    {copied ? 'Copied' : 'Copy'}
                  </button>
                </div>
                <pre className="whitespace-pre-wrap text-xs text-slate-800 bg-slate-50 border border-slate-200 rounded-lg p-4 font-sans leading-relaxed max-h-60 overflow-y-auto">
                  {result.platform_versions[activeTab]}
                </pre>
              </div>
            </div>
          )}
        </div>
      </div>

      {/* Curated Platform Table */}
      {result && (
        <div className="bg-white border border-slate-200 rounded-xl p-6 shadow-sm">
          <h3 className="text-sm font-semibold text-slate-900 mb-1">
            Ranked Platform Recommendations (Curated Table)
          </h3>
          <p className="text-xs text-slate-500 mb-4">
            Costs are approximate reference ranges from TalentLens's curated table.
          </p>
          <div className="overflow-x-auto">
            <table className="w-full text-left text-xs">
              <thead>
                <tr className="border-b border-slate-200 text-slate-500 uppercase tracking-wider">
                  <th className="py-2.5 pr-4">Rank</th>
                  <th className="py-2.5 pr-4">Platform</th>
                  <th className="py-2.5 pr-4">Audience Fit & Reason</th>
                  <th className="py-2.5 pr-4">Level</th>
                  <th className="py-2.5 pr-4">Model</th>
                  <th className="py-2.5">Approximate Cost</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-100">
                {result.recommended_platforms.map((p) => (
                  <tr key={p.platform} className="hover:bg-slate-50">
                    <td className="py-3 pr-4 font-semibold text-blue-600">#{p.rank}</td>
                    <td className="py-3 pr-4 font-semibold text-slate-900">{p.platform}</td>
                    <td className="py-3 pr-4 text-slate-600 max-w-md">{p.reason}</td>
                    <td className="py-3 pr-4 text-slate-700">{p.fresher_vs_experienced}</td>
                    <td className="py-3 pr-4 text-slate-700">{p.free_or_paid}</td>
                    <td className="py-3 text-slate-700 font-medium">{p.approximate_cost}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      )}
    </div>
  );
};
