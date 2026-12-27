from __future__ import annotations

import json
import sqlite3
import uuid
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Iterator

from app.config import DB_PATH, GRAMMAR_TOPICS, TOPIC_BY_NAME, TARGET_COMPANIES
from app.schemas import AttemptRecord, NoteRecord, NoteStructured, ScoreSummary, TopicStat


def _utc_now() -> str:
    return datetime.now(timezone.utc).isoformat()


def get_db_path() -> Path:
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    return DB_PATH


@contextmanager
def get_conn(db_path: Path | None = None) -> Iterator[sqlite3.Connection]:
    path = db_path or get_db_path()
    path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(str(path), timeout=15.0)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode=WAL;")
    conn.execute("PRAGMA foreign_keys=ON;")
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def init_db(db_path: Path | None = None) -> None:
    with get_conn(db_path) as conn:
        conn.executescript(
            """
            CREATE TABLE IF NOT EXISTS app_state (
                key TEXT PRIMARY KEY,
                value TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS active_questions (
                instance_id TEXT PRIMARY KEY,
                question_id TEXT NOT NULL,
                topic TEXT NOT NULL,
                difficulty TEXT NOT NULL,
                company_tag TEXT NOT NULL,
                passage TEXT,
                question TEXT NOT NULL,
                options_json TEXT NOT NULL,
                correct_option TEXT NOT NULL,
                explanation TEXT NOT NULL,
                option_reasons_json TEXT NOT NULL,
                shortcut_tip TEXT NOT NULL,
                source TEXT NOT NULL,
                is_weak_topic_drill INTEGER NOT NULL DEFAULT 0,
                answered INTEGER NOT NULL DEFAULT 0,
                created_at TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS attempts (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                instance_id TEXT UNIQUE NOT NULL,
                question_id TEXT NOT NULL,
                topic TEXT NOT NULL,
                difficulty TEXT NOT NULL,
                company_tag TEXT NOT NULL,
                selected_option TEXT NOT NULL,
                correct_option TEXT NOT NULL,
                is_correct INTEGER NOT NULL,
                session_id TEXT,
                answered_at TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS topic_stats (
                topic TEXT PRIMARY KEY,
                attempted INTEGER NOT NULL DEFAULT 0,
                correct INTEGER NOT NULL DEFAULT 0,
                incorrect INTEGER NOT NULL DEFAULT 0,
                current_streak INTEGER NOT NULL DEFAULT 0,
                last_practiced_at TEXT
            );

            CREATE TABLE IF NOT EXISTS notes (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                slug TEXT UNIQUE NOT NULL,
                topic_name TEXT NOT NULL,
                category_topic TEXT NOT NULL,
                source_raw_text TEXT NOT NULL,
                structured_json TEXT NOT NULL,
                markdown_path TEXT NOT NULL,
                markdown_content TEXT NOT NULL,
                source_mode TEXT NOT NULL,
                created_at TEXT NOT NULL,
                updated_at TEXT NOT NULL
            );

            CREATE INDEX IF NOT EXISTS idx_attempts_topic ON attempts(topic);
            CREATE INDEX IF NOT EXISTS idx_attempts_session ON attempts(session_id);
            CREATE INDEX IF NOT EXISTS idx_notes_topic ON notes(category_topic);
            """
        )

        # Seed default state values safely
        defaults = {
            "current_streak": "0",
            "best_streak": "0",
            "target_company": "All",
        }
        for key, value in defaults.items():
            conn.execute(
                "INSERT OR IGNORE INTO app_state (key, value) VALUES (?, ?)",
                (key, value),
            )

        for t in GRAMMAR_TOPICS:
            conn.execute(
                "INSERT OR IGNORE INTO topic_stats (topic, attempted, correct, incorrect, current_streak, last_practiced_at) VALUES (?, 0, 0, 0, 0, NULL)",
                (t["name"],),
            )


def _get_state(conn: sqlite3.Connection, key: str, default: str = "") -> str:
    row = conn.execute("SELECT value FROM app_state WHERE key = ?", (key,)).fetchone()
    return row["value"] if row else default


def _set_state(conn: sqlite3.Connection, key: str, value: str) -> None:
    conn.execute(
        "INSERT INTO app_state (key, value) VALUES (?, ?) ON CONFLICT(key) DO UPDATE SET value = excluded.value",
        (key, value),
    )


def get_target_company(db_path: Path | None = None) -> str:
    with get_conn(db_path) as conn:
        val = _get_state(conn, "target_company", "All")
        if val == "All" or val in TARGET_COMPANIES:
            return val
        return "All"


def set_target_company(company: str, db_path: Path | None = None) -> str:
    normalized = company.strip()
    if normalized != "All" and normalized not in TARGET_COMPANIES:
        normalized = "All"
    with get_conn(db_path) as conn:
        _set_state(conn, "target_company", normalized)
    return normalized


def _row_to_topic_stat(row: sqlite3.Row) -> TopicStat:
    topic_name = row["topic"]
    meta = TOPIC_BY_NAME.get(topic_name.lower(), {"category": "General"})
    attempted = int(row["attempted"])
    correct = int(row["correct"])
    incorrect = int(row["incorrect"])
    accuracy = round((correct / attempted) * 100.0, 1) if attempted > 0 else 0.0
    is_weak = incorrect >= 2 or (attempted >= 2 and accuracy < 65.0)
    needs_review = (not is_weak) and (incorrect == 1)
    return TopicStat(
        topic=topic_name,
        category=meta["category"],
        attempted=attempted,
        correct=correct,
        incorrect=incorrect,
        accuracy=accuracy,
        current_streak=int(row["current_streak"]),
        is_weak=is_weak,
        needs_review=needs_review,
        last_practiced_at=row["last_practiced_at"],
    )


def get_topic_stats(db_path: Path | None = None) -> list[TopicStat]:
    order_map = {t["name"]: idx for idx, t in enumerate(GRAMMAR_TOPICS)}
    with get_conn(db_path) as conn:
        rows = conn.execute("SELECT * FROM topic_stats").fetchall()
    stats = [_row_to_topic_stat(r) for r in rows]
    stats.sort(key=lambda s: order_map.get(s.topic, 999))
    return stats


def get_weak_topics(db_path: Path | None = None) -> list[TopicStat]:
    stats = get_topic_stats(db_path)
    weak = [s for s in stats if s.is_weak]
    weak.sort(key=lambda s: (-s.incorrect, s.accuracy, s.topic))
    return weak


def get_review_candidate_topics(db_path: Path | None = None) -> list[TopicStat]:
    """Weak topics first; if none yet, topics with any mistake."""
    stats = get_topic_stats(db_path)
    weak = [s for s in stats if s.is_weak]
    if weak:
        weak.sort(key=lambda s: (-s.incorrect, s.accuracy, s.topic))
        return weak
    review = [s for s in stats if s.incorrect > 0]
    review.sort(key=lambda s: (-s.incorrect, s.accuracy, s.topic))
    return review


def get_score_summary(session_id: str | None = None, db_path: Path | None = None) -> ScoreSummary:
    with get_conn(db_path) as conn:
        totals = conn.execute(
            "SELECT COUNT(*) AS attempted, COALESCE(SUM(is_correct), 0) AS correct FROM attempts"
        ).fetchone()
        attempted = int(totals["attempted"])
        correct = int(totals["correct"])
        incorrect = attempted - correct
        accuracy = round((correct / attempted) * 100.0, 1) if attempted > 0 else 0.0

        current_streak = int(_get_state(conn, "current_streak", "0"))
        best_streak = int(_get_state(conn, "best_streak", "0"))

        if session_id:
            sess = conn.execute(
                "SELECT COUNT(*) AS attempted, COALESCE(SUM(is_correct), 0) AS correct FROM attempts WHERE session_id = ?",
                (session_id,),
            ).fetchone()
            s_attempted = int(sess["attempted"])
            s_correct = int(sess["correct"])
        else:
            s_attempted = attempted
            s_correct = correct

        s_accuracy = round((s_correct / s_attempted) * 100.0, 1) if s_attempted > 0 else 0.0

    return ScoreSummary(
        attempted=attempted,
        correct=correct,
        incorrect=incorrect,
        accuracy=accuracy,
        current_streak=current_streak,
        best_streak=best_streak,
        session_attempted=s_attempted,
        session_correct=s_correct,
        session_accuracy=s_accuracy,
    )


def get_recent_attempts(limit: int = 15, db_path: Path | None = None) -> list[AttemptRecord]:
    with get_conn(db_path) as conn:
        rows = conn.execute(
            "SELECT id, topic, difficulty, company_tag, selected_option, correct_option, is_correct, answered_at "
            "FROM attempts ORDER BY id DESC LIMIT ?",
            (limit,),
        ).fetchall()
    return [
        AttemptRecord(
            id=int(r["id"]),
            topic=r["topic"],
            difficulty=r["difficulty"],
            company_tag=r["company_tag"],
            selected_option=r["selected_option"],
            correct_option=r["correct_option"],
            is_correct=bool(r["is_correct"]),
            answered_at=r["answered_at"],
        )
        for r in rows
    ]


def get_seen_question_ids(limit: int = 200, db_path: Path | None = None) -> set[str]:
    with get_conn(db_path) as conn:
        rows = conn.execute(
            "SELECT question_id FROM active_questions ORDER BY created_at DESC LIMIT ?",
            (limit,),
        ).fetchall()
    return {r["question_id"] for r in rows}


def store_active_question(
    *,
    question_id: str,
    topic: str,
    difficulty: str,
    company_tag: str,
    passage: str | None,
    question: str,
    options: dict[str, str],
    correct_option: str,
    explanation: str,
    option_reasons: dict[str, str],
    shortcut_tip: str,
    source: str,
    is_weak_topic_drill: bool = False,
    db_path: Path | None = None,
) -> str:
    instance_id = uuid.uuid4().hex
    with get_conn(db_path) as conn:
        conn.execute(
            """
            INSERT INTO active_questions (
                instance_id, question_id, topic, difficulty, company_tag,
                passage, question, options_json, correct_option, explanation,
                option_reasons_json, shortcut_tip, source, is_weak_topic_drill,
                answered, created_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 0, ?)
            """,
            (
                instance_id,
                question_id,
                topic,
                difficulty,
                company_tag,
                passage,
                question,
                json.dumps(options, ensure_ascii=False),
                correct_option,
                explanation,
                json.dumps(option_reasons, ensure_ascii=False),
                shortcut_tip,
                source,
                1 if is_weak_topic_drill else 0,
                _utc_now(),
            ),
        )
    return instance_id


def get_active_question(instance_id: str, db_path: Path | None = None) -> dict[str, Any] | None:
    with get_conn(db_path) as conn:
        row = conn.execute(
            "SELECT * FROM active_questions WHERE instance_id = ?",
            (instance_id,),
        ).fetchone()
    if not row:
        return None
    return {
        "instance_id": row["instance_id"],
        "question_id": row["question_id"],
        "topic": row["topic"],
        "difficulty": row["difficulty"],
        "company_tag": row["company_tag"],
        "passage": row["passage"],
        "question": row["question"],
        "options": json.loads(row["options_json"]),
        "correct_option": row["correct_option"],
        "explanation": row["explanation"],
        "option_reasons": json.loads(row["option_reasons_json"]),
        "shortcut_tip": row["shortcut_tip"],
        "source": row["source"],
        "is_weak_topic_drill": bool(row["is_weak_topic_drill"]),
        "answered": bool(row["answered"]),
    }


def record_quiz_answer(
    *,
    instance_id: str,
    selected_option: str,
    session_id: str | None = None,
    db_path: Path | None = None,
) -> tuple[dict[str, Any], bool, TopicStat]:
    """Atomically evaluates an unanswered active question and updates scores/stats."""
    now = _utc_now()
    with get_conn(db_path) as conn:
        row = conn.execute(
            "SELECT * FROM active_questions WHERE instance_id = ?",
            (instance_id,),
        ).fetchone()
        if not row:
            raise KeyError("Question instance not found.")
        if int(row["answered"]) == 1:
            raise ValueError("This question has already been answered.")

        correct_option = row["correct_option"]
        is_correct = selected_option == correct_option
        topic = row["topic"]

        conn.execute(
            "UPDATE active_questions SET answered = 1 WHERE instance_id = ?",
            (instance_id,),
        )
        conn.execute(
            """
            INSERT INTO attempts (
                instance_id, question_id, topic, difficulty, company_tag,
                selected_option, correct_option, is_correct, session_id, answered_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                instance_id,
                row["question_id"],
                topic,
                row["difficulty"],
                row["company_tag"],
                selected_option,
                correct_option,
                1 if is_correct else 0,
                session_id,
                now,
            ),
        )

        # Ensure topic_stats row exists (e.g., if Gemini returns a slightly variant topic label)
        conn.execute(
            "INSERT OR IGNORE INTO topic_stats (topic, attempted, correct, incorrect, current_streak, last_practiced_at) VALUES (?, 0, 0, 0, 0, NULL)",
            (topic,),
        )
        if is_correct:
            conn.execute(
                """
                UPDATE topic_stats
                SET attempted = attempted + 1,
                    correct = correct + 1,
                    current_streak = current_streak + 1,
                    last_practiced_at = ?
                WHERE topic = ?
                """,
                (now, topic),
            )
            cur_streak = int(_get_state(conn, "current_streak", "0")) + 1
            best_streak = max(int(_get_state(conn, "best_streak", "0")), cur_streak)
            _set_state(conn, "current_streak", str(cur_streak))
            _set_state(conn, "best_streak", str(best_streak))
        else:
            conn.execute(
                """
                UPDATE topic_stats
                SET attempted = attempted + 1,
                    incorrect = incorrect + 1,
                    current_streak = 0,
                    last_practiced_at = ?
                WHERE topic = ?
                """,
                (now, topic),
            )
            _set_state(conn, "current_streak", "0")

        stat_row = conn.execute("SELECT * FROM topic_stats WHERE topic = ?", (topic,)).fetchone()
        question_data = {
            "instance_id": row["instance_id"],
            "question_id": row["question_id"],
            "topic": topic,
            "difficulty": row["difficulty"],
            "company_tag": row["company_tag"],
            "passage": row["passage"],
            "question": row["question"],
            "options": json.loads(row["options_json"]),
            "correct_option": correct_option,
            "explanation": row["explanation"],
            "option_reasons": json.loads(row["option_reasons_json"]),
            "shortcut_tip": row["shortcut_tip"],
            "source": row["source"],
        }
        return question_data, is_correct, _row_to_topic_stat(stat_row)


def reset_progress(db_path: Path | None = None) -> None:
    with get_conn(db_path) as conn:
        conn.execute("DELETE FROM attempts")
        conn.execute("DELETE FROM active_questions")
        conn.execute(
            "UPDATE topic_stats SET attempted = 0, correct = 0, incorrect = 0, current_streak = 0, last_practiced_at = NULL"
        )
        _set_state(conn, "current_streak", "0")
        _set_state(conn, "best_streak", "0")


def _row_to_note(row: sqlite3.Row) -> NoteRecord:
    return NoteRecord(
        id=int(row["id"]),
        slug=row["slug"],
        topic_name=row["topic_name"],
        category_topic=row["category_topic"],
        source_raw_text=row["source_raw_text"],
        structured_data=NoteStructured.model_validate_json(row["structured_json"]),
        markdown_path=row["markdown_path"],
        markdown_content=row["markdown_content"],
        source_mode=row["source_mode"],
        created_at=row["created_at"],
        updated_at=row["updated_at"],
    )


def ensure_unique_slug(base_slug: str, db_path: Path | None = None) -> str:
    candidate = base_slug
    counter = 2
    with get_conn(db_path) as conn:
        while conn.execute("SELECT 1 FROM notes WHERE slug = ?", (candidate,)).fetchone():
            candidate = f"{base_slug}-{counter}"
            counter += 1
    return candidate


def create_note_record(
    *,
    slug: str,
    topic_name: str,
    category_topic: str,
    source_raw_text: str,
    structured_data: NoteStructured,
    markdown_path: str,
    markdown_content: str,
    source_mode: str,
    db_path: Path | None = None,
) -> NoteRecord:
    now = _utc_now()
    with get_conn(db_path) as conn:
        cur = conn.execute(
            """
            INSERT INTO notes (
                slug, topic_name, category_topic, source_raw_text,
                structured_json, markdown_path, markdown_content,
                source_mode, created_at, updated_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                slug,
                topic_name,
                category_topic,
                source_raw_text,
                structured_data.model_dump_json(),
                markdown_path,
                markdown_content,
                source_mode,
                now,
                now,
            ),
        )
        note_id = int(cur.lastrowid)
        row = conn.execute("SELECT * FROM notes WHERE id = ?", (note_id,)).fetchone()
    return _row_to_note(row)


def list_notes(
    search: str | None = None,
    category_topic: str | None = None,
    db_path: Path | None = None,
) -> list[NoteRecord]:
    query = "SELECT * FROM notes WHERE 1=1"
    params: list[Any] = []
    if category_topic and category_topic != "All":
        query += " AND category_topic = ?"
        params.append(category_topic)
    if search and search.strip():
        like = f"%{search.strip()}%"
        query += " AND (topic_name LIKE ? OR markdown_content LIKE ? OR category_topic LIKE ?)"
        params.extend([like, like, like])
    query += " ORDER BY updated_at DESC, id DESC"
    with get_conn(db_path) as conn:
        rows = conn.execute(query, params).fetchall()
    return [_row_to_note(r) for r in rows]


def get_note_by_id(note_id: int, db_path: Path | None = None) -> NoteRecord | None:
    with get_conn(db_path) as conn:
        row = conn.execute("SELECT * FROM notes WHERE id = ?", (note_id,)).fetchone()
    return _row_to_note(row) if row else None


def update_note_record(
    *,
    note_id: int,
    topic_name: str,
    category_topic: str,
    structured_data: NoteStructured,
    markdown_content: str,
    source_mode: str = "manual",
    db_path: Path | None = None,
) -> NoteRecord | None:
    now = _utc_now()
    with get_conn(db_path) as conn:
        existing = conn.execute("SELECT id FROM notes WHERE id = ?", (note_id,)).fetchone()
        if not existing:
            return None
        conn.execute(
            """
            UPDATE notes
            SET topic_name = ?,
                category_topic = ?,
                structured_json = ?,
                markdown_content = ?,
                source_mode = ?,
                updated_at = ?
            WHERE id = ?
            """,
            (
                topic_name,
                category_topic,
                structured_data.model_dump_json(),
                markdown_content,
                source_mode,
                now,
                note_id,
            ),
        )
        row = conn.execute("SELECT * FROM notes WHERE id = ?", (note_id,)).fetchone()
    return _row_to_note(row)


def delete_note_record(note_id: int, db_path: Path | None = None) -> NoteRecord | None:
    with get_conn(db_path) as conn:
        row = conn.execute("SELECT * FROM notes WHERE id = ?", (note_id,)).fetchone()
        if not row:
            return None
        note = _row_to_note(row)
        conn.execute("DELETE FROM notes WHERE id = ?", (note_id,))
    return note


def count_notes(db_path: Path | None = None) -> int:
    with get_conn(db_path) as conn:
        row = conn.execute("SELECT COUNT(*) AS cnt FROM notes").fetchone()
    return int(row["cnt"])
