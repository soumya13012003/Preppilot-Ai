from __future__ import annotations

from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from app import config, database, main, notes_exporter
from app.offline_lessons import OFFLINE_LESSONS
from app.offline_questions import OFFLINE_QUESTIONS


@pytest.fixture()
def client(tmp_path: Path, monkeypatch: pytest.MonkeyPatch):
    db_file = tmp_path / "test_exam_prep.db"
    notes_dir = tmp_path / "notes"
    notes_dir.mkdir(parents=True, exist_ok=True)

    monkeypatch.setattr(config, "DB_PATH", db_file)
    monkeypatch.setattr(database, "DB_PATH", db_file)
    monkeypatch.setattr(notes_exporter, "NOTES_DIR", notes_dir)
    monkeypatch.setattr(config, "GEMINI_API_KEY", "")
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)

    database.init_db(db_file)
    with TestClient(main.app) as tc:
        yield tc, notes_dir


def test_offline_content_completeness_and_validity():
    expected_topics = set(config.TOPIC_NAMES)
    assert len(expected_topics) == 16
    assert set(OFFLINE_LESSONS.keys()) == expected_topics

    for topic_name, lesson in OFFLINE_LESSONS.items():
        assert lesson["simple_explanation"]
        assert len(lesson["rules"]) >= 5, f"Missing rules in {topic_name}"
        assert len(lesson["examples"]) >= 2, f"Missing examples in {topic_name}"
        assert len(lesson["common_mistakes"]) >= 2, f"Missing mistakes in {topic_name}"
        assert len(lesson["shortcuts"]) >= 3, f"Missing shortcuts in {topic_name}"

    assert len(OFFLINE_QUESTIONS) == 64
    seen_ids = set()
    by_topic: dict[str, int] = {t: 0 for t in expected_topics}
    for q in OFFLINE_QUESTIONS:
        assert q["id"] not in seen_ids
        seen_ids.add(q["id"])
        assert q["topic"] in expected_topics
        assert q["difficulty"] in config.DIFFICULTY_LEVELS
        assert q["company_tag"] in config.TARGET_COMPANIES
        assert set(q["options"].keys()) == {"A", "B", "C", "D"}
        assert q["correct_option"] in {"A", "B", "C", "D"}
        assert q["explanation"].strip()
        assert set(q["option_reasons"].keys()) == {"A", "B", "C", "D"}
        assert q["shortcut_tip"].strip()
        by_topic[q["topic"]] += 1

    for topic_name, count in by_topic.items():
        assert count == 4, f"Expected 4 questions for {topic_name}, got {count}"


def test_meta_health_and_preferences(client):
    tc, _ = client
    health = tc.get("/api/health")
    assert health.status_code == 200
    assert health.json()["status"] == "ok"
    assert health.json()["ai_configured"] is False

    meta = tc.get("/api/meta")
    assert meta.status_code == 200
    body = meta.json()
    assert len(body["topics"]) == 16
    assert body["companies"] == config.TARGET_COMPANIES
    assert body["offline_bank_count"] == 64

    pref = tc.put("/api/preferences", json={"target_company": "Infosys"})
    assert pref.status_code == 200
    assert pref.json()["target_company"] == "Infosys"

    ai_test = tc.post("/api/ai/test")
    assert ai_test.status_code == 200
    assert ai_test.json()["ok"] is False
    assert ai_test.json()["status"] == "missing_key"


def test_module_a_lessons_and_ai_fallback(client):
    tc, _ = client
    for t in config.GRAMMAR_TOPICS:
        resp = tc.get(f"/api/topics/{t['id']}/lesson?company=TCS")
        assert resp.status_code == 200
        data = resp.json()
        assert data["topic"] == t["name"]
        assert data["source"] == "offline"
        assert len(data["rules"]) >= 5

    missing = tc.get("/api/topics/nonexistent-topic/lesson")
    assert missing.status_code == 404

    ai_resp = tc.get("/api/topics/tenses/lesson?use_ai=true")
    assert ai_resp.status_code == 200
    assert ai_resp.json()["warning"] is not None


def test_module_b_never_reveals_answer_before_attempt_and_tracks_weak_topics(client):
    tc, _ = client

    # Request two questions on Articles and deliberately answer both wrong
    for _ in range(2):
        nxt = tc.post(
            "/api/quiz/next",
            json={
                "topic": "Articles",
                "difficulty": "Placement Exam Level",
                "company": "Infosys",
                "session_id": "s1",
                "prefer_ai": False,
            },
        )
        assert nxt.status_code == 200
        q_pub = nxt.json()
        assert q_pub["topic"] == "Articles"
        assert set(q_pub["options"].keys()) == {"A", "B", "C", "D"}

        # CRITICAL invariant: answer & explanation MUST NOT leak prior to submission
        for forbidden in ("correct_option", "explanation", "option_reasons", "shortcut_tip"):
            assert forbidden not in q_pub

        # Find true answer from bank strictly inside the test so we can test wrong submission
        bank_q = next(q for q in OFFLINE_QUESTIONS if q["id"] == q_pub["question_id"])
        wrong_choice = next(opt for opt in ("A", "B", "C", "D") if opt != bank_q["correct_option"])

        ans = tc.post(
            "/api/quiz/answer",
            json={
                "instance_id": q_pub["instance_id"],
                "selected_option": wrong_choice,
                "session_id": "s1",
            },
        )
        assert ans.status_code == 200
        res = ans.json()
        assert res["is_correct"] is False
        assert res["correct_option"] == bank_q["correct_option"]
        assert len(res["option_feedback"]) == 4

        # Double submission must be blocked
        dup = tc.post(
            "/api/quiz/answer",
            json={
                "instance_id": q_pub["instance_id"],
                "selected_option": bank_q["correct_option"],
                "session_id": "s1",
            },
        )
        assert dup.status_code == 409

    # Articles must now be flagged as a weak topic
    dash = tc.get("/api/dashboard?session_id=s1").json()
    assert dash["score_summary"]["attempted"] == 2
    assert dash["score_summary"]["correct"] == 0
    assert dash["score_summary"]["incorrect"] == 2
    assert any(w["topic"] == "Articles" for w in dash["weak_topics"])

    # Weak Topics drill should target Articles
    drill = tc.post(
        "/api/quiz/next",
        json={"topic": "Weak Topics", "difficulty": "Easy", "session_id": "s1", "prefer_ai": False},
    ).json()
    assert drill["topic"] == "Articles"
    assert drill["is_weak_topic_drill"] is True

    # Reset progress clears stats
    reset = tc.post("/api/progress/reset")
    assert reset.status_code == 200
    assert reset.json()["score_summary"]["attempted"] == 0


def test_module_c_ambiguity_clarification_export_edit_and_delete(client):
    tc, notes_dir = client

    # Vague input triggers clarification instead of inventing facts
    vague = tc.post("/api/notes/create", json={"raw_text": "use it properly", "prefer_ai": False})
    assert vague.status_code == 200
    v_body = vague.json()
    assert v_body["status"] == "needs_clarification"
    assert len(v_body["clarification_questions"]) >= 1
    assert v_body["note"] is None

    # Reply with clarification -> creates full 8-section note & writes .md file
    created = tc.post(
        "/api/notes/create",
        json={
            "raw_text": "use it properly",
            "previous_raw_text": "use it properly",
            "clarification_reply": "I mean the article 'an' before silent-h words like an honest engineer and an hour.",
            "topic_hint": "Articles",
            "prefer_ai": False,
        },
    )
    assert created.status_code == 200
    c_body = created.json()
    assert c_body["status"] == "created"
    note = c_body["note"]
    assert note is not None
    assert "silent-h" in note["source_raw_text"]

    # Exported Markdown file exists with all 8 headings and collapsible answer key
    md_files = list(notes_dir.glob("*.md"))
    assert len(md_files) == 1
    md_text = md_files[0].read_text(encoding="utf-8")
    for heading in (
        "## 1. Definition",
        "## 2. Important Rules",
        "## 3. Examples",
        "## 4. Important Exceptions",
        "## 5. Exam Shortcuts",
        "## 6. Common Mistakes",
        "## 7. Quick Revision",
        "## 8. Practice Questions",
        "<details>",
    ):
        assert heading in md_text

    # Search, edit, download, and delete
    listed = tc.get("/api/notes?search=silent-h").json()
    assert len(listed) == 1

    edited = tc.put(
        f"/api/notes/{note['id']}",
        json={
            "topic_name": "Articles — Silent H Rule",
            "category_topic": "Articles",
            "definition": "Use 'an' before silent-h words starting with a vowel sound.",
            "important_rules": ["Always check pronunciation sound, not spelling."],
            "examples": ["an hour", "an honest person"],
            "important_exceptions": ["'a university' uses 'a' because it begins with a 'yoo' sound."],
            "exam_shortcuts": ["Say the word aloud mentally."],
            "common_mistakes": ["Wrong: a hour -> Correct: an hour"],
            "quick_revision": ["Sound decides a vs an."],
            "practice_questions": note["structured_data"]["practice_questions"],
        },
    )
    assert edited.status_code == 200
    assert edited.json()["topic_name"] == "Articles — Silent H Rule"
    assert "Articles — Silent H Rule" in md_files[0].read_text(encoding="utf-8")

    dl = tc.get(f"/api/notes/{note['id']}/download")
    assert dl.status_code == 200
    assert "Articles — Silent H Rule" in dl.text

    deleted = tc.delete(f"/api/notes/{note['id']}")
    assert deleted.status_code == 200
    assert not md_files[0].exists()


def test_slug_path_traversal_protection():
    slug = notes_exporter.slugify_topic("../../etc/passwd")
    assert "/" not in slug and ".." not in slug
    path = notes_exporter._safe_note_path("../../evil")
    assert path.parent == notes_exporter.NOTES_DIR.resolve()


def test_tutor_chat_offline_routing(client):
    tc, _ = client
    r1 = tc.post("/api/chat", json={"message": "What are my weak topics?"}).json()
    assert r1["intent"] == "progress_check"
    assert r1["suggested_action"]["tab"] == "quiz"

    r2 = tc.post("/api/chat", json={"message": "Quiz me on Prepositions at Hard level"}).json()
    assert r2["intent"] == "quiz_request"
    assert r2["suggested_action"]["topic"] == "Prepositions"
    assert r2["suggested_action"]["difficulty"] == "Hard"

    r3 = tc.post("/api/chat", json={"message": "Convert this rule into notes: No sooner pairs with than."}).json()
    assert r3["intent"] == "note_creation"
    assert r3["suggested_action"]["tab"] == "notes"


def test_index_and_static_served(client):
    tc, _ = client
    idx = tc.get("/")
    assert idx.status_code == 200
    assert "PrepPilot AI" in idx.text
    assert tc.get("/static/styles.css").status_code == 200
    assert tc.get("/static/app.js").status_code == 200


def test_basic_auth_protection_when_password_configured(client, monkeypatch: pytest.MonkeyPatch):
    import base64

    tc, _ = client
    monkeypatch.setenv("APP_USERNAME", "student")
    monkeypatch.setenv("APP_PASSWORD", "secret-pass-123")

    # Health check stays open for Render probes
    assert tc.get("/api/health").status_code == 200

    # Protected routes require valid credentials
    unauth = tc.get("/")
    assert unauth.status_code == 401
    assert "Basic" in unauth.headers.get("www-authenticate", "")
    assert tc.get("/api/dashboard").status_code == 401

    bad_token = base64.b64encode(b"student:wrong").decode("ascii")
    assert tc.get("/api/dashboard", headers={"Authorization": f"Basic {bad_token}"}).status_code == 401
    assert tc.get("/api/dashboard", headers={"Authorization": "Basic !!!invalid!!!"}).status_code == 401

    good_token = base64.b64encode(b"student:secret-pass-123").decode("ascii")
    ok_resp = tc.get("/api/dashboard", headers={"Authorization": f"Basic {good_token}"})
    assert ok_resp.status_code == 200
    assert tc.get("/", headers={"Authorization": f"Basic {good_token}"}).status_code == 200
