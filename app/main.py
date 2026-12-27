from __future__ import annotations

import base64
import logging
import secrets
from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException, Query, Request
from fastapi.responses import FileResponse, PlainTextResponse, Response
from fastapi.staticfiles import StaticFiles

from app.config import (
    DIFFICULTY_LEVELS,
    GRAMMAR_TOPICS,
    STATIC_DIR,
    TARGET_COMPANIES,
    get_app_auth_credentials,
    get_gemini_model,
    is_gemini_configured,
)
from app.database import (
    count_notes,
    create_note_record,
    delete_note_record,
    ensure_unique_slug,
    get_note_by_id,
    get_recent_attempts,
    get_review_candidate_topics,
    get_score_summary,
    get_seen_question_ids,
    get_target_company,
    get_topic_stats,
    get_weak_topics,
    init_db,
    list_notes,
    record_quiz_answer,
    reset_progress,
    set_target_company,
    store_active_question,
    update_note_record,
)
from app.gemini_service import (
    generate_gemini_chat,
    generate_gemini_lesson,
    generate_gemini_mcq,
    generate_gemini_note,
    test_gemini_connection,
)
from app.notes_exporter import (
    delete_note_markdown,
    render_note_markdown,
    slugify_topic,
    write_note_markdown,
)
from app.offline_engine import (
    build_offline_note,
    detect_ambiguity,
    get_offline_lesson,
    offline_tutor_reply,
    resolve_topic_name,
    select_offline_question,
)
from app.offline_questions import OFFLINE_QUESTIONS
from app.schemas import (
    ChatRequest,
    ChatResponse,
    DashboardResponse,
    LessonContent,
    NoteCreateRequest,
    NoteCreateResponse,
    NoteRecord,
    NoteStructured,
    NoteUpdateRequest,
    OptionFeedback,
    PreferencesUpdateRequest,
    QuizAnswerRequest,
    QuizAnswerResponse,
    QuizNextRequest,
    QuizQuestionPublic,
    TopicInfo,
)

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    yield


app = FastAPI(
    title="Personal Exam Preparation AI Agent",
    description="Placement exam English grammar tutor, interactive MCQ engine, weak-topic tracker, and structured Markdown note builder.",
    version="1.0.0",
    lifespan=lifespan,
)


@app.middleware("http")
async def optional_basic_auth(request: Request, call_next):
    """Protect all routes (except /api/health) when APP_PASSWORD is configured."""
    if request.url.path == "/api/health":
        return await call_next(request)

    creds = get_app_auth_credentials()
    if creds is None:
        return await call_next(request)

    expected_user, expected_pass = creds
    auth_header = request.headers.get("authorization", "")
    authorized = False
    if auth_header.lower().startswith("basic "):
        try:
            decoded = base64.b64decode(auth_header[6:].strip(), validate=True).decode("utf-8")
            if ":" in decoded:
                given_user, given_pass = decoded.split(":", 1)
                user_ok = secrets.compare_digest(given_user.encode("utf-8"), expected_user.encode("utf-8"))
                pass_ok = secrets.compare_digest(given_pass.encode("utf-8"), expected_pass.encode("utf-8"))
                authorized = user_ok and pass_ok
        except Exception:
            authorized = False

    if not authorized:
        return Response(
            content="Authentication required.",
            status_code=401,
            headers={"WWW-Authenticate": 'Basic realm="PrepPilot AI", charset="UTF-8"'},
        )

    return await call_next(request)


@app.get("/api/meta")
def get_meta():
    return {
        "topics": [TopicInfo(**t).model_dump() for t in GRAMMAR_TOPICS],
        "companies": TARGET_COMPANIES,
        "difficulties": DIFFICULTY_LEVELS,
        "ai_configured": is_gemini_configured(),
        "gemini_model": get_gemini_model(),
        "target_company": get_target_company(),
        "offline_bank_count": len(OFFLINE_QUESTIONS),
    }


@app.get("/api/health")
def health_check():
    return {
        "status": "ok",
        "ai_configured": is_gemini_configured(),
        "offline_bank_count": len(OFFLINE_QUESTIONS),
    }


@app.post("/api/ai/test")
def api_test_ai():
    return test_gemini_connection()


@app.put("/api/preferences")
def update_preferences(payload: PreferencesUpdateRequest):
    saved = set_target_company(payload.target_company)
    return {"target_company": saved}


@app.get("/api/dashboard", response_model=DashboardResponse)
def get_dashboard(session_id: str | None = Query(default=None)):
    ai_ok = is_gemini_configured()
    return DashboardResponse(
        ai_configured=ai_ok,
        gemini_model=get_gemini_model(),
        mode_label=f"Gemini AI ({get_gemini_model()})" if ai_ok else "Offline Built-in Mode",
        target_company=get_target_company(),
        score_summary=get_score_summary(session_id=session_id),
        topic_stats=get_topic_stats(),
        weak_topics=get_weak_topics(),
        recent_attempts=get_recent_attempts(limit=15),
        notes_count=count_notes(),
        offline_bank_count=len(OFFLINE_QUESTIONS),
    )


@app.post("/api/progress/reset")
def api_reset_progress():
    reset_progress()
    return {"status": "reset", "score_summary": get_score_summary().model_dump()}


# --- Module A: Grammar Learning ---

@app.get("/api/topics/{topic_id}/lesson", response_model=LessonContent)
def get_topic_lesson(
    topic_id: str,
    company: str | None = Query(default=None),
    use_ai: bool = Query(default=False),
):
    resolved = resolve_topic_name(topic_id)
    if not resolved:
        raise HTTPException(status_code=404, detail=f"Topic '{topic_id}' not found.")

    warning: str | None = None
    if use_ai:
        if is_gemini_configured():
            try:
                return generate_gemini_lesson(resolved, company=company)
            except Exception as exc:
                logger.warning("Gemini lesson fallback triggered: %s", exc)
                warning = "Gemini AI was unavailable just now, so the verified built-in lesson is shown instead."
        else:
            warning = "No GEMINI_API_KEY is configured in .env. Showing the built-in lesson in Offline Mode."

    lesson = get_offline_lesson(resolved, company=company)
    if warning:
        lesson.warning = warning
    return lesson


# --- Module B: Interactive MCQ Practice ---

@app.post("/api/quiz/next", response_model=QuizQuestionPublic)
def quiz_next(payload: QuizNextRequest):
    difficulty = payload.difficulty if payload.difficulty in DIFFICULTY_LEVELS else "Placement Exam Level"
    company = payload.company if payload.company and payload.company != "All" else None
    weak_candidates = get_review_candidate_topics()

    question_dict: dict | None = None
    is_weak_drill = False
    source = "offline"
    warning: str | None = None

    if payload.prefer_ai and is_gemini_configured():
        try:
            question_dict, is_weak_drill = generate_gemini_mcq(
                topic=payload.topic,
                difficulty=difficulty,
                company=company,
                weak_topics=weak_candidates,
            )
            source = "gemini"
        except Exception as exc:
            logger.warning("Gemini MCQ fallback triggered: %s", exc)
            warning = "Gemini AI call failed; served a verified question from the offline bank."

    if question_dict is None:
        seen_ids = get_seen_question_ids(limit=120)
        question_dict, is_weak_drill = select_offline_question(
            topic=payload.topic,
            difficulty=difficulty,
            company=company,
            seen_ids=seen_ids,
            weak_candidates=weak_candidates,
        )
        source = "offline"

    instance_id = store_active_question(
        question_id=question_dict["id"],
        topic=question_dict["topic"],
        difficulty=question_dict["difficulty"],
        company_tag=question_dict["company_tag"],
        passage=question_dict.get("passage"),
        question=question_dict["question"],
        options=question_dict["options"],
        correct_option=question_dict["correct_option"],
        explanation=question_dict["explanation"],
        option_reasons=question_dict["option_reasons"],
        shortcut_tip=question_dict.get("shortcut_tip", ""),
        source=source,
        is_weak_topic_drill=is_weak_drill,
    )

    # Strictly NEVER include correct_option, explanation, or option_reasons here!
    return QuizQuestionPublic(
        instance_id=instance_id,
        question_id=question_dict["id"],
        topic=question_dict["topic"],
        difficulty=question_dict["difficulty"],
        company_tag=question_dict["company_tag"],
        passage=question_dict.get("passage"),
        question=question_dict["question"],
        options=question_dict["options"],
        source=source,
        is_weak_topic_drill=is_weak_drill,
        warning=warning,
    )


@app.post("/api/quiz/answer", response_model=QuizAnswerResponse)
def quiz_answer(payload: QuizAnswerRequest):
    try:
        q_data, is_correct, topic_stat = record_quiz_answer(
            instance_id=payload.instance_id,
            selected_option=payload.selected_option,
            session_id=payload.session_id,
        )
    except KeyError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except ValueError as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc

    options: dict[str, str] = q_data["options"]
    reasons: dict[str, str] = q_data["option_reasons"]
    correct_opt = q_data["correct_option"]

    option_feedback = [
        OptionFeedback(
            option=letter,
            text=options.get(letter, ""),
            is_correct=(letter == correct_opt),
            is_selected=(letter == payload.selected_option),
            reason=reasons.get(letter, ""),
        )
        for letter in ("A", "B", "C", "D")
    ]

    weak_topics = get_weak_topics()
    recommended_next = weak_topics[0].topic if weak_topics else None

    return QuizAnswerResponse(
        instance_id=q_data["instance_id"],
        topic=q_data["topic"],
        difficulty=q_data["difficulty"],
        company_tag=q_data["company_tag"],
        question=q_data["question"],
        selected_option=payload.selected_option,
        correct_option=correct_opt,
        is_correct=is_correct,
        explanation=q_data["explanation"],
        option_feedback=option_feedback,
        shortcut_tip=q_data["shortcut_tip"],
        score_summary=get_score_summary(session_id=payload.session_id),
        topic_stat=topic_stat,
        weak_topics=weak_topics,
        recommended_next_topic=recommended_next,
    )


# --- Module C: Automatic Note Creation & Library ---

@app.post("/api/notes/create", response_model=NoteCreateResponse)
def create_note(payload: NoteCreateRequest):
    base_raw = (payload.previous_raw_text or payload.raw_text).strip()
    if not base_raw:
        raise HTTPException(status_code=400, detail="Please enter a grammar rule, concept, or study points.")

    warning: str | None = None
    used_source = "offline"

    if payload.prefer_ai and is_gemini_configured():
        try:
            status, questions, topic_name, category_topic, structured = generate_gemini_note(
                raw_text=base_raw,
                topic_hint=payload.topic_hint,
                clarification_reply=payload.clarification_reply,
            )
            used_source = "gemini"
            if status == "needs_clarification":
                return NoteCreateResponse(
                    status="needs_clarification",
                    clarification_questions=questions,
                    note=None,
                    source="gemini",
                )
            if structured is None:
                raise RuntimeError("Gemini returned empty structured notes.")
            return _persist_new_note(
                topic_name=topic_name,
                category_topic=category_topic,
                raw_text=base_raw if not payload.clarification_reply else f"{base_raw}\n\nClarification: {payload.clarification_reply.strip()}",
                structured=structured,
                source_mode="gemini",
                warning=None,
            )
        except Exception as exc:
            logger.warning("Gemini note generation fallback triggered: %s", exc)
            warning = "Gemini AI was unavailable; structured notes were created using the offline formatter."

    # Offline path with ambiguity detection
    clarification_qs = detect_ambiguity(base_raw, clarification_reply=payload.clarification_reply)
    if clarification_qs:
        return NoteCreateResponse(
            status="needs_clarification",
            clarification_questions=clarification_qs,
            note=None,
            source="offline",
            warning=warning,
        )

    topic_name, category_topic, structured = build_offline_note(
        raw_text=base_raw,
        topic_hint=payload.topic_hint,
        clarification_reply=payload.clarification_reply,
    )
    full_raw = base_raw if not payload.clarification_reply else f"{base_raw}\n\nClarification: {payload.clarification_reply.strip()}"
    return _persist_new_note(
        topic_name=topic_name,
        category_topic=category_topic,
        raw_text=full_raw,
        structured=structured,
        source_mode=used_source,
        warning=warning,
    )


def _persist_new_note(
    *,
    topic_name: str,
    category_topic: str,
    raw_text: str,
    structured: NoteStructured,
    source_mode: str,
    warning: str | None,
) -> NoteCreateResponse:
    slug = ensure_unique_slug(slugify_topic(topic_name))
    md_content = render_note_markdown(structured, category_topic=category_topic)
    md_path = write_note_markdown(slug, md_content)
    record = create_note_record(
        slug=slug,
        topic_name=topic_name,
        category_topic=category_topic,
        source_raw_text=raw_text,
        structured_data=structured,
        markdown_path=f"notes/{md_path.name}",
        markdown_content=md_content,
        source_mode=source_mode,
    )
    return NoteCreateResponse(
        status="created",
        note=record,
        source=source_mode,
        warning=warning,
    )


@app.get("/api/notes", response_model=list[NoteRecord])
def get_notes(
    search: str | None = Query(default=None),
    category: str | None = Query(default=None),
):
    return list_notes(search=search, category_topic=category)


@app.get("/api/notes/{note_id}", response_model=NoteRecord)
def get_single_note(note_id: int):
    note = get_note_by_id(note_id)
    if not note:
        raise HTTPException(status_code=404, detail="Note not found.")
    return note


@app.get("/api/notes/{note_id}/download")
def download_note_markdown(note_id: int):
    note = get_note_by_id(note_id)
    if not note:
        raise HTTPException(status_code=404, detail="Note not found.")
    filename = f"{slugify_topic(note.slug)}.md"
    return PlainTextResponse(
        content=note.markdown_content,
        media_type="text/markdown; charset=utf-8",
        headers={"Content-Disposition": f'attachment; filename="{filename}"'},
    )


@app.put("/api/notes/{note_id}", response_model=NoteRecord)
def edit_note(note_id: int, payload: NoteUpdateRequest):
    existing = get_note_by_id(note_id)
    if not existing:
        raise HTTPException(status_code=404, detail="Note not found.")
    category = payload.category_topic or existing.category_topic
    structured = NoteStructured(
        topic_name=payload.topic_name.strip() or existing.topic_name,
        definition=payload.definition.strip(),
        important_rules=[x.strip() for x in payload.important_rules if x.strip()],
        examples=[x.strip() for x in payload.examples if x.strip()],
        important_exceptions=[x.strip() for x in payload.important_exceptions if x.strip()],
        exam_shortcuts=[x.strip() for x in payload.exam_shortcuts if x.strip()],
        common_mistakes=[x.strip() for x in payload.common_mistakes if x.strip()],
        quick_revision=[x.strip() for x in payload.quick_revision if x.strip()],
        practice_questions=payload.practice_questions,
    )
    md_content = render_note_markdown(structured, category_topic=category)
    write_note_markdown(existing.slug, md_content)
    updated = update_note_record(
        note_id=note_id,
        topic_name=structured.topic_name,
        category_topic=category,
        structured_data=structured,
        markdown_content=md_content,
        source_mode="manual",
    )
    assert updated is not None
    return updated


@app.delete("/api/notes/{note_id}")
def remove_note(note_id: int):
    deleted = delete_note_record(note_id)
    if not deleted:
        raise HTTPException(status_code=404, detail="Note not found.")
    delete_note_markdown(deleted.slug)
    return {"status": "deleted", "id": note_id}


# --- Unified Tutor Chat ---

@app.post("/api/chat", response_model=ChatResponse)
def tutor_chat(payload: ChatRequest):
    weak_topics = get_weak_topics()
    if is_gemini_configured():
        try:
            score = get_score_summary()
            return generate_gemini_chat(
                message=payload.message,
                company=payload.company or get_target_company(),
                history=payload.history,
                weak_topics=weak_topics,
                score_attempted=score.attempted,
                score_accuracy=score.accuracy,
            )
        except Exception as exc:
            logger.warning("Gemini chat fallback triggered: %s", exc)
            reply = offline_tutor_reply(payload.message, weak_topics)
            reply.warning = "Gemini AI was unavailable; responded using the offline tutor router."
            return reply
    return offline_tutor_reply(payload.message, weak_topics)


# --- Static Frontend ---

if STATIC_DIR.exists():
    app.mount("/static", StaticFiles(directory=str(STATIC_DIR)), name="static")


@app.get("/")
def serve_index():
    index_path = STATIC_DIR / "index.html"
    if not index_path.exists():
        raise HTTPException(status_code=500, detail="Frontend assets missing.")
    return FileResponse(str(index_path))
