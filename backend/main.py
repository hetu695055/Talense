from __future__ import annotations

import time
from pathlib import Path
from typing import Literal, Optional

from fastapi import FastAPI, File, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import PlainTextResponse, Response
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

from backend import db
from backend.data.sample_jds import SAMPLE_JDS
from backend.data.synthetic_resumes import get_synthetic_resumes
from backend.schemas import (
    CalibrationRequest,
    CandidateScore,
    DecisionStatus,
    FeedbackReport,
    JobPostResult,
    Resume,
    RoleCriteria,
)
from backend.services.ingestion import ingest_file
from backend.services.insights import apply_calibration, detect_hidden_gems, detect_red_flags, run_bias_audit
from backend.services.job_post import generate_job_post
from backend.services.outputs import (
    build_feedback_report,
    build_interview_kit,
    export_shortlist_csv,
    generate_feedback_pdf,
    send_test_email,
)
from backend.services.role_intake import parse_jd_to_criteria
from backend.services.scoring import score_resumes_pipeline

app = FastAPI(title="TalentLens AI HR Agent", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

db.init_db()


class ParseJDRequest(BaseModel):
    jd_text: str
    role_id: Optional[str] = "default-role"


class DecisionRequest(BaseModel):
    decision: DecisionStatus


class FeedbackDraftRequest(BaseModel):
    outcome: Optional[Literal["shortlisted", "on_hold", "rejected"]] = None


class SendTestEmailRequest(BaseModel):
    recipient: str
    report: FeedbackReport


class JobPostRequest(BaseModel):
    jd_text: str
    title: str = "Full-Stack Product Engineer"
    role_type: str = "tech"
    experience_band: str = "experienced"


@app.get("/api/health")
def health() -> dict:
    return {"status": "ok", "service": "TalentLens"}


@app.get("/api/sample-jds")
def get_sample_jds() -> list[dict]:
    return SAMPLE_JDS


@app.post("/api/role/parse", response_model=RoleCriteria)
async def parse_role(req: ParseJDRequest) -> RoleCriteria:
    role = await parse_jd_to_criteria(req.jd_text, role_id=req.role_id or "default-role")
    db.save_role(role)
    return role


@app.put("/api/role/{role_id}", response_model=RoleCriteria)
def update_role(role_id: str, role: RoleCriteria) -> RoleCriteria:
    role.role_id = role_id
    db.save_role(role)
    return role


@app.get("/api/role/{role_id}", response_model=RoleCriteria)
def get_role(role_id: str) -> RoleCriteria:
    role = db.load_role(role_id)
    if not role:
        raise HTTPException(status_code=404, detail="Role not found")
    return role


@app.post("/api/resumes/load-synthetic")
def load_synthetic_batch() -> dict:
    resumes = get_synthetic_resumes()
    db.clear_resumes()
    db.save_resumes(resumes)
    return {"count": len(resumes), "is_synthetic": True}


@app.post("/api/resumes/upload")
async def upload_resumes(files: list[UploadFile] = File(...)) -> dict:
    ingested: list[Resume] = []
    for f in files:
        content = await f.read()
        ingested.extend(ingest_file(f.filename or "resume.txt", content, is_synthetic=False))
    existing = db.load_resumes()
    merged = {r.id: r for r in existing}
    for r in ingested:
        merged[r.id] = r
    db.save_resumes(list(merged.values()))
    return {"uploaded": len(ingested), "total": len(merged)}


@app.get("/api/resumes", response_model=list[Resume])
def list_resumes() -> list[Resume]:
    return db.load_resumes()


@app.post("/api/score/{role_id}")
async def run_scoring(role_id: str, top_n: int = 30) -> dict:
    role = db.load_role(role_id)
    if not role:
        raise HTTPException(status_code=404, detail="Role not found. Parse a JD first.")
    resumes = db.load_resumes()
    if not resumes:
        raise HTTPException(status_code=400, detail="No resumes loaded. Upload a batch or load synthetic resumes.")

    t0 = time.perf_counter()
    scores = await score_resumes_pipeline(resumes, role, top_n=top_n)
    resumes_by_id = {r.id: r for r in resumes}

    existing_map = {s.resume_id: s for s in db.load_scores(role_id)}
    for s in scores:
        if s.resume_id in existing_map:
            s.decision = existing_map[s.resume_id].decision
        res = resumes_by_id.get(s.resume_id)
        if res:
            s.red_flags = detect_red_flags(res, role.jd_text)

    scores = detect_hidden_gems(scores, resumes_by_id)
    db.save_scores(role_id, scores)
    elapsed_ms = round((time.perf_counter() - t0) * 1000, 1)

    return {
        "role_id": role_id,
        "count": len(scores),
        "elapsed_ms": elapsed_ms,
        "scores": scores,
    }


@app.get("/api/scores/{role_id}", response_model=list[CandidateScore])
def get_scores(role_id: str) -> list[CandidateScore]:
    return db.load_scores(role_id)


@app.post("/api/scores/{role_id}/reweight", response_model=list[CandidateScore])
def reweight_scores(role_id: str, role: RoleCriteria) -> list[CandidateScore]:
    db.save_role(role)
    scores = db.load_scores(role_id)
    resumes_by_id = {r.id: r for r in db.load_resumes()}
    weight_map = {c.id: c.weight for c in role.criteria}

    for s in scores:
        w_sum = 0.0
        w_tot = 0.0
        penalty = 0.0
        for cs in s.criteria:
            w = weight_map.get(cs.criterion_id, cs.weight)
            cs.weight = w
            if cs.tier == "deal_breaker":
                if cs.score < 40:
                    penalty += 25.0
                continue
            w_sum += cs.score * w
            w_tot += w
        base = (w_sum / w_tot) if w_tot > 0 else s.embedding_score
        s.total = round(max(0.0, min(100.0, base - penalty)), 1)
        s.fit_band = "Strong" if s.total >= 75.0 else ("Good" if s.total >= 55.0 else "Developing")

    scores = detect_hidden_gems(scores, resumes_by_id)
    db.save_scores(role_id, scores)
    return scores


@app.post("/api/scores/{role_id}/calibrate")
def calibrate_scores(role_id: str, req: CalibrationRequest) -> dict:
    scores = db.load_scores(role_id)
    resumes_by_id = {r.id: r for r in db.load_resumes()}
    updated, note = apply_calibration(scores, resumes_by_id, req.samples)
    updated = detect_hidden_gems(updated, resumes_by_id)
    db.save_scores(role_id, updated)
    return {"preference_note": note, "scores": updated}


@app.post("/api/scores/{role_id}/{resume_id}/decision", response_model=CandidateScore)
def set_decision(role_id: str, resume_id: str, req: DecisionRequest) -> CandidateScore:
    scores = db.load_scores(role_id)
    resumes_by_id = {r.id: r for r in db.load_resumes()}
    target = next((s for s in scores if s.resume_id == resume_id), None)
    if not target:
        raise HTTPException(status_code=404, detail="Candidate score not found")
    target.decision = req.decision
    scores = detect_hidden_gems(scores, resumes_by_id)
    db.save_scores(role_id, scores)
    return next(s for s in scores if s.resume_id == resume_id)


@app.post("/api/bias-audit/{role_id}")
async def bias_audit(role_id: str) -> dict:
    role = db.load_role(role_id)
    if not role:
        raise HTTPException(status_code=404, detail="Role not found")
    resumes = db.load_resumes()
    scores = db.load_scores(role_id)
    if not resumes or not scores:
        raise HTTPException(status_code=400, detail="Run scoring before bias audit")
    result = await run_bias_audit(resumes, role, scores)
    return result.model_dump()


@app.post("/api/feedback/{role_id}/{resume_id}", response_model=FeedbackReport)
def get_feedback_draft(role_id: str, resume_id: str, req: FeedbackDraftRequest) -> FeedbackReport:
    role = db.load_role(role_id)
    scores = db.load_scores(role_id)
    resumes_by_id = {r.id: r for r in db.load_resumes()}
    score = next((s for s in scores if s.resume_id == resume_id), None)
    resume = resumes_by_id.get(resume_id)
    if not role or not score or not resume:
        raise HTTPException(status_code=404, detail="Candidate or role not found")
    return build_feedback_report(score, resume, role, outcome=req.outcome)


@app.post("/api/feedback/{role_id}/{resume_id}/pdf")
def download_feedback_pdf(role_id: str, resume_id: str, req: FeedbackDraftRequest) -> Response:
    report = get_feedback_draft(role_id, resume_id, req)
    pdf_bytes = generate_feedback_pdf(report)
    return Response(
        content=pdf_bytes,
        media_type="application/pdf",
        headers={"Content-Disposition": f"attachment; filename=feedback-{resume_id}.pdf"},
    )


@app.post("/api/feedback/{role_id}/send-test")
def send_feedback_test(role_id: str, req: SendTestEmailRequest) -> dict:
    ok, msg = send_test_email(req.report, req.recipient)
    db.log_feedback_send(role_id, req.report, req.recipient, "test_send")
    return {"ok": ok, "message": msg}


@app.get("/api/feedback/logs")
def get_feedback_logs() -> list[dict]:
    return db.list_feedback_logs()


@app.get("/api/interview-kit/{role_id}/{resume_id}")
def get_interview_kit(role_id: str, resume_id: str) -> dict:
    role = db.load_role(role_id)
    scores = db.load_scores(role_id)
    resumes_by_id = {r.id: r for r in db.load_resumes()}
    score = next((s for s in scores if s.resume_id == resume_id), None)
    resume = resumes_by_id.get(resume_id)
    if not role or not score or not resume:
        raise HTTPException(status_code=404, detail="Candidate or role not found")
    return build_interview_kit(score, resume, role).model_dump()


@app.get("/api/export/{role_id}/csv")
def export_csv(role_id: str) -> PlainTextResponse:
    scores = db.load_scores(role_id)
    resumes_by_id = {r.id: r for r in db.load_resumes()}
    csv_text = export_shortlist_csv(scores, resumes_by_id)
    return PlainTextResponse(
        content=csv_text,
        media_type="text/csv",
        headers={"Content-Disposition": f"attachment; filename=talentlens-{role_id}.csv"},
    )


@app.post("/api/job-post/generate", response_model=JobPostResult)
def create_job_post(req: JobPostRequest) -> JobPostResult:
    return generate_job_post(
        jd_text=req.jd_text,
        title=req.title,
        role_type=req.role_type,
        experience_band=req.experience_band,
    )


frontend_dist = Path(__file__).resolve().parent.parent / "frontend" / "dist"
if frontend_dist.exists():
    app.mount("/", StaticFiles(directory=str(frontend_dist), html=True), name="frontend")
