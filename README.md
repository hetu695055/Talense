# TalentLens: AI HR Agent

> **The agent recommends, the recruiter decides.** Nothing is sent or rejected automatically.

TalentLens is an end-to-end AI HR screening and hiring workflow agent built for recruiters:
- **Evidence-linked reasoning**: Every criterion score includes an exact resume quote verified in code (`exact` / `fuzzy`), what is missing, and a confidence level. Unverified quotes are dropped and confidence is lowered.
- **Recruiter calibration + Hidden-gem lane**: Rate 3–5 diverse sample resumes to adapt weights and scoring preferences; surface strong transferable-skill candidates (bottom half of keyword match, top 20% transferable depth) that keyword filters miss.
- **Candidate feedback report**: Human-approved, tone-adapted HTML email + optional ReportLab PDF for shortlisted, on-hold, and rejected candidates (with DPDP Act & anti-bias guardrails, never exposing internal scores or other candidates).
- **Job Post Studio**: JD to ready-to-publish posting, bias-wording check, per-platform versions, and ranked platform recommendations from a curated table (Naukri, LinkedIn, Internshala, Wellfound, Indeed, foundit, Company Careers) with `"approximate"` cost notes.
- **India-ready structured extraction**: Notice period, CTC, location, and fresher/experienced status.
- **Trust extras**: Anonymized vs. original bias audit, red flags phrased strictly as interview questions, and tailored 5-question interview kits.

## Measured Performance
- **35 synthetic resumes** screened end-to-end via `/api/score/{role_id}` (TF-IDF + numpy cosine first pass, concurrent criterion scoring, quote verification, red-flag checks, and hidden-gem detection): **37.4 ms** server time (**0.05 s** wall time in local deterministic mode).

## Quickstart

### 1. Backend + Built UI (Single Server)
```powershell
python -m pip install -r requirements.txt
cd frontend
npm install
npm run build
cd ..
python -m uvicorn backend.main:app --host 127.0.0.1 --port 8000
```
Open `http://127.0.0.1:8000` in your browser.

### 2. Run Tests
```powershell
python -m pytest -v
```

*Disclaimer: All demo candidates are synthetic resumes. Resumes are only sent to a third-party LLM API when `GEMINI_API_KEY` is configured with user consent.*
