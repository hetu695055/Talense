import React, { useEffect, useState } from 'react';
import { Briefcase, LayoutDashboard, Megaphone, Shield } from 'lucide-react';
import { api } from './api';
import type {
  BiasAuditResult,
  CalibrationSample,
  CandidateScore,
  DecisionStatus,
  Resume,
  RoleCriteria,
  SampleJD,
} from './types';
import { RoleSetup } from './components/RoleSetup';
import { ShortlistDashboard } from './components/ShortlistDashboard';
import { CandidateDetail } from './components/CandidateDetail';
import { JobPostStudio } from './components/JobPostStudio';
import { BiasAuditModal, BulkFeedbackModal, CalibrationPanel } from './components/Modals';

type Screen = 'role' | 'dashboard' | 'detail' | 'jobpost';

export function App() {
  const [screen, setScreen] = useState<Screen>('role');
  const [sampleJDs, setSampleJDs] = useState<SampleJD[]>([]);
  const [role, setRole] = useState<RoleCriteria | null>(null);
  const [resumes, setResumes] = useState<Resume[]>([]);
  const [scores, setScores] = useState<CandidateScore[]>([]);
  const [selectedScore, setSelectedScore] = useState<CandidateScore | null>(null);
  const [elapsedMs, setElapsedMs] = useState<number | null>(null);
  const [calibrationNote, setCalibrationNote] = useState('');
  const [loading, setLoading] = useState(false);

  const [calibrationOpen, setCalibrationOpen] = useState(false);
  const [biasModalOpen, setBiasModalOpen] = useState(false);
  const [biasAudit, setBiasAudit] = useState<BiasAuditResult | null>(null);
  const [biasLoading, setBiasLoading] = useState(false);
  const [bulkOpen, setBulkOpen] = useState(false);

  useEffect(() => {
    api.getSampleJDs().then(setSampleJDs).catch(() => {});
  }, []);

  const handleParseJD = async (jdText: string) => {
    setLoading(true);
    try {
      const parsed = await api.parseRole(jdText, 'default-role');
      setRole(parsed);
    } finally {
      setLoading(false);
    }
  };

  const handleUpdateRole = (updated: RoleCriteria) => {
    setRole(updated);
    api.updateRole(updated.role_id, updated).catch(() => {});
  };

  const handleLoadSynthetic = async () => {
    setLoading(true);
    try {
      await api.loadSyntheticResumes();
      const list = await api.listResumes();
      setResumes(list);
      if (role) {
        const res = await api.runScoring(role.role_id);
        setScores(res.scores);
        setElapsedMs(res.elapsed_ms);
      }
    } finally {
      setLoading(false);
    }
  };

  const handleUploadFiles = async (files: FileList) => {
    setLoading(true);
    try {
      await api.uploadResumes(files);
      const list = await api.listResumes();
      setResumes(list);
    } finally {
      setLoading(false);
    }
  };

  const handleRunScoring = async () => {
    if (!role) return;
    setLoading(true);
    try {
      const res = await api.runScoring(role.role_id);
      setScores(res.scores);
      setElapsedMs(res.elapsed_ms);
    } finally {
      setLoading(false);
    }
  };

  const handleReweight = async (updatedRole: RoleCriteria) => {
    setRole(updatedRole);
    setLoading(true);
    try {
      const updated = await api.reweightScores(updatedRole.role_id, updatedRole);
      setScores(updated);
    } finally {
      setLoading(false);
    }
  };

  const handleApplyCalibration = async (samples: CalibrationSample[]) => {
    if (!role) return;
    setLoading(true);
    try {
      const res = await api.calibrateScores(role.role_id, samples);
      setScores(res.scores);
      setCalibrationNote(res.preference_note);
      setCalibrationOpen(false);
    } finally {
      setLoading(false);
    }
  };

  const handleDecision = async (resumeId: string, decision: DecisionStatus) => {
    if (!role) return;
    const updated = await api.setDecision(role.role_id, resumeId, decision);
    setScores((prev) => prev.map((s) => (s.resume_id === resumeId ? updated : s)));
    if (selectedScore?.resume_id === resumeId) {
      setSelectedScore(updated);
    }
  };

  const handleOpenBiasAudit = async () => {
    if (!role) return;
    setBiasModalOpen(true);
    setBiasLoading(true);
    try {
      const res = await api.runBiasAudit(role.role_id);
      setBiasAudit(res);
    } finally {
      setBiasLoading(false);
    }
  };

  const selectedResume = selectedScore
    ? resumes.find((r) => r.id === selectedScore.resume_id)
    : undefined;

  return (
    <div className="min-h-screen flex flex-col bg-slate-50">
      {/* Top Navbar */}
      <header className="bg-white border-b border-slate-200 sticky top-0 z-30">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 h-16 flex items-center justify-between gap-4">
          <div className="flex items-center gap-3">
            <div className="w-8 h-8 rounded-lg bg-blue-600 text-white flex items-center justify-center font-bold text-sm">
              TL
            </div>
            <div>
              <span className="font-bold text-slate-900 tracking-tight">TalentLens</span>
              <span className="hidden sm:inline text-xs text-slate-500 ml-2">
                AI HR Agent · Recruiter Decides
              </span>
            </div>
          </div>

          <nav className="flex items-center gap-1.5">
            <button
              onClick={() => setScreen('role')}
              className={`inline-flex items-center gap-1.5 text-xs font-medium px-3 py-2 rounded-lg transition ${
                screen === 'role'
                  ? 'bg-blue-600 text-white'
                  : 'text-slate-600 hover:bg-slate-100'
              }`}
            >
              <Briefcase className="w-3.5 h-3.5" />
              Role Setup
            </button>
            <button
              onClick={() => setScreen('dashboard')}
              className={`inline-flex items-center gap-1.5 text-xs font-medium px-3 py-2 rounded-lg transition ${
                screen === 'dashboard' || screen === 'detail'
                  ? 'bg-blue-600 text-white'
                  : 'text-slate-600 hover:bg-slate-100'
              }`}
            >
              <LayoutDashboard className="w-3.5 h-3.5" />
              Shortlist Dashboard
            </button>
            <button
              onClick={() => setScreen('jobpost')}
              className={`inline-flex items-center gap-1.5 text-xs font-medium px-3 py-2 rounded-lg transition ${
                screen === 'jobpost'
                  ? 'bg-blue-600 text-white'
                  : 'text-slate-600 hover:bg-slate-100'
              }`}
            >
              <Megaphone className="w-3.5 h-3.5" />
              Job Post Studio
            </button>
          </nav>
        </div>

        {/* DPDP & Synthetic Data Trust Banner */}
        <div className="bg-slate-50 border-t border-slate-100 px-4 sm:px-6 py-1.5">
          <div className="max-w-7xl mx-auto flex items-center justify-between text-[11px] text-slate-500">
            <span className="inline-flex items-center gap-1.5">
              <Shield className="w-3.5 h-3.5 text-blue-600" />
              DPDP Act aligned: human-in-the-loop approval required for all actions. Demo uses synthetic resumes.
            </span>
            <span className="hidden md:inline">
              Quotes verified in code · Flags phrased as questions
            </span>
          </div>
        </div>
      </header>

      {/* Main Content */}
      <main className="flex-1 max-w-7xl w-full mx-auto px-4 sm:px-6 py-6">
        {screen === 'role' && (
          <RoleSetup
            sampleJDs={sampleJDs}
            role={role}
            onParseJD={handleParseJD}
            onUpdateRole={handleUpdateRole}
            onNext={() => setScreen('dashboard')}
            loading={loading}
          />
        )}

        {screen === 'dashboard' && (
          <ShortlistDashboard
            role={role}
            resumes={resumes}
            scores={scores}
            elapsedMs={elapsedMs}
            calibrationNote={calibrationNote}
            loading={loading}
            onLoadSynthetic={handleLoadSynthetic}
            onUploadFiles={handleUploadFiles}
            onRunScoring={handleRunScoring}
            onReweight={handleReweight}
            onSelectCandidate={(s) => {
              setSelectedScore(s);
              setScreen('detail');
            }}
            onOpenCalibration={() => setCalibrationOpen(true)}
            onOpenBiasAudit={handleOpenBiasAudit}
            onOpenBulkFeedback={() => setBulkOpen(true)}
          />
        )}

        {screen === 'detail' && selectedScore && role && (
          <CandidateDetail
            roleId={role.role_id}
            score={selectedScore}
            resume={selectedResume}
            onBack={() => setScreen('dashboard')}
            onDecision={handleDecision}
          />
        )}

        {screen === 'jobpost' && <JobPostStudio role={role} />}
      </main>

      {/* Modals & Panels */}
      <CalibrationPanel
        open={calibrationOpen}
        onClose={() => setCalibrationOpen(false)}
        scores={scores}
        onApply={handleApplyCalibration}
        loading={loading}
      />
      <BiasAuditModal
        open={biasModalOpen}
        onClose={() => setBiasModalOpen(false)}
        audit={biasAudit}
        loading={biasLoading}
      />
      {role && (
        <BulkFeedbackModal
          open={bulkOpen}
          onClose={() => setBulkOpen(false)}
          roleId={role.role_id}
          scores={scores}
        />
      )}
    </div>
  );
}

export default App;
