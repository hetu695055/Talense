from __future__ import annotations

import json
import sqlite3
from pathlib import Path
from typing import Optional

from backend.schemas import CandidateScore, FeedbackReport, Resume, RoleCriteria

DB_PATH = Path("talentlens.db")


def get_conn() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db() -> None:
    with get_conn() as conn:
        conn.executescript(
            """
            CREATE TABLE IF NOT EXISTS roles (
                role_id TEXT PRIMARY KEY,
                data_json TEXT NOT NULL,
                updated_at DATETIME DEFAULT CURRENT_TIMESTAMP
            );
            CREATE TABLE IF NOT EXISTS resumes (
                id TEXT PRIMARY KEY,
                data_json TEXT NOT NULL,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP
            );
            CREATE TABLE IF NOT EXISTS scores (
                role_id TEXT NOT NULL,
                resume_id TEXT NOT NULL,
                data_json TEXT NOT NULL,
                updated_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                PRIMARY KEY (role_id, resume_id)
            );
            CREATE TABLE IF NOT EXISTS feedback_logs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                role_id TEXT NOT NULL,
                resume_id TEXT NOT NULL,
                outcome TEXT NOT NULL,
                recipient TEXT NOT NULL,
                subject TEXT NOT NULL,
                mode TEXT NOT NULL,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP
            );
            """
        )


def save_role(role: RoleCriteria) -> None:
    with get_conn() as conn:
        conn.execute(
            "INSERT OR REPLACE INTO roles (role_id, data_json, updated_at) VALUES (?, ?, CURRENT_TIMESTAMP)",
            (role.role_id, role.model_dump_json()),
        )


def load_role(role_id: str) -> Optional[RoleCriteria]:
    with get_conn() as conn:
        row = conn.execute("SELECT data_json FROM roles WHERE role_id = ?", (role_id,)).fetchone()
        return RoleCriteria.model_validate_json(row["data_json"]) if row else None


def save_resumes(resumes: list[Resume]) -> None:
    with get_conn() as conn:
        conn.executemany(
            "INSERT OR REPLACE INTO resumes (id, data_json) VALUES (?, ?)",
            [(r.id, r.model_dump_json()) for r in resumes],
        )


def load_resumes() -> list[Resume]:
    with get_conn() as conn:
        rows = conn.execute("SELECT data_json FROM resumes ORDER BY id").fetchall()
        return [Resume.model_validate_json(r["data_json"]) for r in rows]


def clear_resumes() -> None:
    with get_conn() as conn:
        conn.execute("DELETE FROM resumes")
        conn.execute("DELETE FROM scores")


def save_scores(role_id: str, scores: list[CandidateScore]) -> None:
    with get_conn() as conn:
        conn.executemany(
            "INSERT OR REPLACE INTO scores (role_id, resume_id, data_json, updated_at) VALUES (?, ?, ?, CURRENT_TIMESTAMP)",
            [(role_id, s.resume_id, s.model_dump_json()) for s in scores],
        )


def load_scores(role_id: str) -> list[CandidateScore]:
    with get_conn() as conn:
        rows = conn.execute("SELECT data_json FROM scores WHERE role_id = ?", (role_id,)).fetchall()
        scores = [CandidateScore.model_validate_json(r["data_json"]) for r in rows]
        return sorted(scores, key=lambda s: s.total, reverse=True)


def log_feedback_send(role_id: str, report: FeedbackReport, recipient: str, mode: str) -> None:
    with get_conn() as conn:
        conn.execute(
            "INSERT INTO feedback_logs (role_id, resume_id, outcome, recipient, subject, mode) VALUES (?, ?, ?, ?, ?, ?)",
            (role_id, report.resume_id, report.outcome, recipient, report.email_subject, mode),
        )


def list_feedback_logs(limit: int = 50) -> list[dict]:
    with get_conn() as conn:
        rows = conn.execute(
            "SELECT id, role_id, resume_id, outcome, recipient, subject, mode, created_at FROM feedback_logs ORDER BY id DESC LIMIT ?",
            (limit,),
        ).fetchall()
        return [dict(r) for r in rows]
