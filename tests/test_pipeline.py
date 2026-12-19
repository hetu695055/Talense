from __future__ import annotations

import asyncio

from fastapi.testclient import TestClient

from backend.data.sample_jds import SAMPLE_JDS
from backend.data.synthetic_resumes import get_synthetic_resumes
from backend.main import app
from backend.schemas import CalibrationSample
from backend.services.ingestion import extract_india_fields, ingest_file
from backend.services.insights import apply_calibration, detect_hidden_gems, detect_red_flags, run_bias_audit
from backend.services.job_post import check_bias_wording, generate_job_post
from backend.services.outputs import build_feedback_report, export_shortlist_csv, generate_feedback_pdf
from backend.services.role_intake import parse_jd_to_criteria
from backend.services.scoring import score_resumes_pipeline, verify_quote


def test_quote_verification_drops_fabricated_quotes():
    raw = "Built React + TypeScript invoice dashboard reducing load time by 42% for 18k SMBs."
    ok, mtype, cleaned = verify_quote("invoice dashboard reducing load time by 42%", raw)
    assert ok is True
    assert mtype == "exact"
    assert "42%" in cleaned

    ok_bad, mtype_bad, cleaned_bad = verify_quote("Led a team of 50 Kubernetes engineers at Google", raw)
    assert ok_bad is False
    assert mtype_bad == "none"
    assert cleaned_bad == ""


def test_india_field_extraction():
    txt = "Aarav\nLocation: Bengaluru\nNotice Period: 15 days\nCTC: 16 LPA\nStatus: Experienced"
    fields = extract_india_fields(txt)
    assert fields["location"] == "Bengaluru"
    assert fields["notice_period"] == "15 days"
    assert fields["ctc"] == "16 LPA"
    assert fields["is_fresher"] is False

    res = ingest_file("test.txt", txt.encode("utf-8"))
    assert len(res) == 1
    assert res[0].location == "Bengaluru"


def test_end_to_end_scoring_hidden_gems_and_calibration():
    resumes = get_synthetic_resumes()
    assert len(resumes) == 35
    role = asyncio.run(parse_jd_to_criteria(SAMPLE_JDS[0]["jd_text"], role_id="test-role"))
    scores = asyncio.run(score_resumes_pipeline(resumes, role, top_n=30))
    assert len(scores) == 35

    resumes_by_id = {r.id: r for r in resumes}
    for s in scores:
        s.red_flags = detect_red_flags(resumes_by_id[s.resume_id], role.jd_text)
    scores = detect_hidden_gems(scores, resumes_by_id)

    hidden_gems = [s for s in scores if "Hidden gem" in s.badges]
    assert len(hidden_gems) >= 1

    # Verify all red flags are phrased as questions
    flagged = [s for s in scores if s.red_flags]
    assert len(flagged) >= 1
    for s in flagged:
        for rf in s.red_flags:
            assert rf.interview_question.strip().endswith("?")

    # Calibration
    samples = [
        CalibrationSample(resume_id="syn-009", vote="up", note="Love transferable Go/Vue builders"),
        CalibrationSample(resume_id="syn-015", vote="down", note="Too much buzzword fluff"),
    ]
    cal_scores, note = apply_calibration(scores, resumes_by_id, samples)
    assert "Calibrated from 2 samples" in note
    assert len(cal_scores) == 35

    # Bias audit
    audit = asyncio.run(run_bias_audit(resumes[:10], role, scores[:10]))
    assert audit.mean_abs_rank_shift >= 0


def test_feedback_guardrails_pdf_csv_and_job_post():
    resumes = get_synthetic_resumes()
    role = asyncio.run(parse_jd_to_criteria(SAMPLE_JDS[0]["jd_text"], role_id="test-role-2"))
    scores = asyncio.run(score_resumes_pipeline(resumes[:5], role, top_n=5))

    for outcome in ("shortlisted", "on_hold", "rejected"):
        rep = build_feedback_report(scores[0], resumes[0], role, outcome=outcome)
        assert rep.outcome == outcome
        assert "UNSUBSCRIBE" in rep.email_html
        assert str(scores[0].total) not in rep.email_html  # Never leak internal numeric score
        pdf_bytes = generate_feedback_pdf(rep)
        assert pdf_bytes.startswith(b"%PDF")

    csv_text = export_shortlist_csv(scores, {r.id: r for r in resumes[:5]})
    assert "Notice Period" in csv_text

    findings = check_bias_wording("Looking for a young rockstar ninja with aggressive manpower.")
    assert len(findings) >= 3
    jp = generate_job_post("Looking for a rockstar React engineer", title="Frontend Engineer")
    assert len(jp.recommended_platforms) == 7
    assert all("approximate" in p.approximate_cost.lower() for p in jp.recommended_platforms)


def test_fastapi_endpoints():
    client = TestClient(app)
    assert client.get("/api/health").status_code == 200
    assert client.post("/api/resumes/load-synthetic").json()["count"] == 35
    r = client.post("/api/role/parse", json={"jd_text": SAMPLE_JDS[0]["jd_text"], "role_id": "api-test"})
    assert r.status_code == 200
    s = client.post("/api/score/api-test")
    assert s.status_code == 200
    assert s.json()["count"] == 35
