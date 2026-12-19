import type {
  BiasAuditResult,
  CalibrationSample,
  CandidateScore,
  DecisionStatus,
  FeedbackReport,
  InterviewKit,
  JobPostResult,
  Resume,
  RoleCriteria,
  SampleJD,
} from './types';

async function request<T>(url: string, options?: RequestInit): Promise<T> {
  const res = await fetch(url, options);
  if (!res.ok) {
    const text = await res.text();
    throw new Error(text || `HTTP ${res.status}`);
  }
  return res.json();
}

export const api = {
  getSampleJDs: () => request<SampleJD[]>('/api/sample-jds'),

  parseRole: (jd_text: string, role_id = 'default-role') =>
    request<RoleCriteria>('/api/role/parse', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ jd_text, role_id }),
    }),

  updateRole: (role_id: string, role: RoleCriteria) =>
    request<RoleCriteria>(`/api/role/${role_id}`, {
      method: 'PUT',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(role),
    }),

  loadSyntheticResumes: () =>
    request<{ count: number; is_synthetic: boolean }>('/api/resumes/load-synthetic', {
      method: 'POST',
    }),

  uploadResumes: (files: FileList) => {
    const form = new FormData();
    Array.from(files).forEach((f) => form.append('files', f));
    return request<{ uploaded: number; total: number }>('/api/resumes/upload', {
      method: 'POST',
      body: form,
    });
  },

  listResumes: () => request<Resume[]>('/api/resumes'),

  runScoring: (role_id: string) =>
    request<{ role_id: string; count: number; elapsed_ms: number; scores: CandidateScore[] }>(
      `/api/score/${role_id}`,
      { method: 'POST' },
    ),

  reweightScores: (role_id: string, role: RoleCriteria) =>
    request<CandidateScore[]>(`/api/scores/${role_id}/reweight`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(role),
    }),

  calibrateScores: (role_id: string, samples: CalibrationSample[]) =>
    request<{ preference_note: string; scores: CandidateScore[] }>(
      `/api/scores/${role_id}/calibrate`,
      {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ role_id, samples }),
      },
    ),

  setDecision: (role_id: string, resume_id: string, decision: DecisionStatus) =>
    request<CandidateScore>(`/api/scores/${role_id}/${resume_id}/decision`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ decision }),
    }),

  runBiasAudit: (role_id: string) =>
    request<BiasAuditResult>(`/api/bias-audit/${role_id}`, { method: 'POST' }),

  getFeedbackDraft: (role_id: string, resume_id: string, outcome?: 'shortlisted' | 'on_hold' | 'rejected') =>
    request<FeedbackReport>(`/api/feedback/${role_id}/${resume_id}`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ outcome: outcome || null }),
    }),

  sendTestEmail: (role_id: string, recipient: string, report: FeedbackReport) =>
    request<{ ok: boolean; message: string }>(`/api/feedback/${role_id}/send-test`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ recipient, report }),
    }),

  getInterviewKit: (role_id: string, resume_id: string) =>
    request<InterviewKit>(`/api/interview-kit/${role_id}/${resume_id}`),

  generateJobPost: (jd_text: string, title: string, role_type: string, experience_band: string) =>
    request<JobPostResult>('/api/job-post/generate', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ jd_text, title, role_type, experience_band }),
    }),
};
