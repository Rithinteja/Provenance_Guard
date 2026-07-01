import json
import sqlite3
import uuid
from datetime import datetime, timezone

from config import DATABASE_PATH


def init_db():
    conn = sqlite3.connect(DATABASE_PATH)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS content (
            content_id TEXT PRIMARY KEY,
            creator_id TEXT NOT NULL,
            text_preview TEXT NOT NULL,
            attribution TEXT NOT NULL,
            confidence REAL NOT NULL,
            llm_score REAL NOT NULL,
            stylometric_score REAL NOT NULL,
            status TEXT NOT NULL DEFAULT 'classified',
            appeal_reasoning TEXT,
            created_at TEXT NOT NULL,
            updated_at TEXT NOT NULL
        )
    """)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS audit_log (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            content_id TEXT NOT NULL,
            creator_id TEXT NOT NULL,
            event_type TEXT NOT NULL,
            attribution TEXT,
            confidence REAL,
            llm_score REAL,
            stylometric_score REAL,
            status TEXT,
            appeal_reasoning TEXT,
            timestamp TEXT NOT NULL,
            details TEXT
        )
    """)
    conn.commit()
    conn.close()


def save_submission(
    creator_id: str,
    text: str,
    attribution: str,
    confidence: float,
    llm_score: float,
    stylometric_score: float,
) -> str:
    content_id = str(uuid.uuid4())
    now = _utc_now()
    preview = text[:200]

    conn = sqlite3.connect(DATABASE_PATH)
    conn.execute(
        """
        INSERT INTO content
        (content_id, creator_id, text_preview, attribution, confidence,
         llm_score, stylometric_score, status, created_at, updated_at)
        VALUES (?, ?, ?, ?, ?, ?, ?, 'classified', ?, ?)
        """,
        (
            content_id,
            creator_id,
            preview,
            attribution,
            confidence,
            llm_score,
            stylometric_score,
            now,
            now,
        ),
    )
    conn.commit()
    conn.close()

    log_entry(
        content_id=content_id,
        creator_id=creator_id,
        event_type="classification",
        attribution=attribution,
        confidence=confidence,
        llm_score=llm_score,
        stylometric_score=stylometric_score,
        status="classified",
    )

    return content_id


def submit_appeal(content_id: str, creator_reasoning: str) -> dict | None:
    conn = sqlite3.connect(DATABASE_PATH)
    conn.row_factory = sqlite3.Row
    row = conn.execute(
        "SELECT * FROM content WHERE content_id = ?", (content_id,)
    ).fetchone()

    if not row:
        conn.close()
        return None

    now = _utc_now()
    conn.execute(
        """
        UPDATE content
        SET status = 'under_review', appeal_reasoning = ?, updated_at = ?
        WHERE content_id = ?
        """,
        (creator_reasoning, now, content_id),
    )
    conn.commit()
    conn.close()

    log_entry(
        content_id=content_id,
        creator_id=row["creator_id"],
        event_type="appeal",
        attribution=row["attribution"],
        confidence=row["confidence"],
        llm_score=row["llm_score"],
        stylometric_score=row["stylometric_score"],
        status="under_review",
        appeal_reasoning=creator_reasoning,
        details=json.dumps(
            {
                "original_classification": row["attribution"],
                "original_confidence": row["confidence"],
            }
        ),
    )

    return {
        "content_id": content_id,
        "status": "under_review",
        "original_attribution": row["attribution"],
        "original_confidence": row["confidence"],
    }


def log_entry(
    content_id: str,
    creator_id: str,
    event_type: str,
    attribution: str = None,
    confidence: float = None,
    llm_score: float = None,
    stylometric_score: float = None,
    status: str = None,
    appeal_reasoning: str = None,
    details: str = None,
):
    conn = sqlite3.connect(DATABASE_PATH)
    conn.execute(
        """
        INSERT INTO audit_log
        (content_id, creator_id, event_type, attribution, confidence,
         llm_score, stylometric_score, status, appeal_reasoning, timestamp, details)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (
            content_id,
            creator_id,
            event_type,
            attribution,
            confidence,
            llm_score,
            stylometric_score,
            status,
            appeal_reasoning,
            _utc_now(),
            details,
        ),
    )
    conn.commit()
    conn.close()


def get_log_entries(limit: int = 50) -> list[dict]:
    conn = sqlite3.connect(DATABASE_PATH)
    conn.row_factory = sqlite3.Row
    rows = conn.execute(
        """
        SELECT content_id, creator_id, event_type, attribution, confidence,
               llm_score, stylometric_score, status, appeal_reasoning, timestamp, details
        FROM audit_log
        ORDER BY id DESC
        LIMIT ?
        """,
        (limit,),
    ).fetchall()
    conn.close()

    return [dict(row) for row in rows]


def _utc_now() -> str:
    return datetime.now(timezone.utc).isoformat()
