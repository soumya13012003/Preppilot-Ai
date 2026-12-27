from __future__ import annotations

import logging
import time
import uuid

from app.config import (
    TARGET_COMPANIES,
    TOPIC_NAMES,
    get_gemini_api_key,
    get_gemini_model,
    is_gemini_configured,
)
from app.offline_engine import resolve_topic_name
from app.schemas import (
    ChatMessage,
    ChatResponse,
    GeminiLessonSchema,
    GeminiMCQSchema,
    GeminiNoteGenerationSchema,
    LessonContent,
    NoteStructured,
    SuggestedAction,
    TopicStat,
)

logger = logging.getLogger(__name__)

SYSTEM_ROLE = (
    "You are a Personal Exam Preparation AI Assistant preparing a beginner-friendly student for competitive "
    "placement examinations: Infosys, Capgemini, Cognizant, TCS, Wipro, and Accenture. "
    "Be organized, accurate, exam-oriented, concise, and beginner-friendly."
)


def _get_client():
    from google import genai  # Lazy import so offline mode works cleanly without SDK issues

    api_key = get_gemini_api_key()
    if not api_key:
        raise RuntimeError("GEMINI_API_KEY is not configured.")
    return genai.Client(api_key=api_key)


def _generate_structured(prompt: str, schema_cls, system_instruction: str = SYSTEM_ROLE):
    client = _get_client()
    model = get_gemini_model()
    response = client.models.generate_content(
        model=model,
        contents=prompt,
        config={
            "system_instruction": system_instruction,
            "response_mime_type": "application/json",
            "response_schema": schema_cls,
            "temperature": 0.4,
        },
    )
    if getattr(response, "parsed", None) is not None:
        return response.parsed
    return schema_cls.model_validate_json(response.text)


def generate_gemini_lesson(topic: str, company: str | None = None) -> LessonContent:
    resolved = resolve_topic_name(topic) or topic
    target = company if company and company != "All" else "Infosys, Capgemini, Cognizant, TCS, Wipro, and Accenture"
    prompt = (
        f"Create a placement-exam grammar lesson for the topic: '{resolved}'.\n"
        f"Target exams: {target}.\n"
        "Provide:\n"
        "- simple_explanation: clear beginner-friendly English explanation.\n"
        "- rules: 5 to 7 crisp, accurate grammatical rules.\n"
        "- examples: 4 to 5 simple and exam-level examples with short annotations explaining the rule.\n"
        "- common_mistakes: 3 to 4 wrong vs correct placement exam traps with clear reasons.\n"
        "- shortcuts: 3 to 4 practical shortcuts and fast solving techniques.\n"
        "- exam_tips: 2 to 3 targeted tips for the placement exams named above."
    )
    parsed: GeminiLessonSchema = _generate_structured(prompt, GeminiLessonSchema)
    return LessonContent(
        topic=resolved,
        category="AI Deep Dive",
        simple_explanation=parsed.simple_explanation,
        rules=parsed.rules,
        examples=parsed.examples,
        common_mistakes=parsed.common_mistakes,
        shortcuts=parsed.shortcuts,
        exam_tips=parsed.exam_tips,
        company_focus=company if company and company != "All" else None,
        source="gemini",
    )


def generate_gemini_mcq(
    *,
    topic: str,
    difficulty: str,
    company: str | None,
    weak_topics: list[TopicStat],
) -> tuple[dict, bool]:
    is_weak_drill = topic.strip().lower() in {"weak topics", "weak"}
    resolved = resolve_topic_name(topic)
    if is_weak_drill and weak_topics:
        chosen_topic = weak_topics[0].topic
    elif resolved:
        chosen_topic = resolved
    else:
        chosen_topic = "one topic chosen from: " + ", ".join(TOPIC_NAMES)
        is_weak_drill = False

    company_instruction = (
        company if company and company in TARGET_COMPANIES else "one of Infosys, Capgemini, Cognizant, TCS, Wipro, Accenture"
    )
    passage_rule = (
        "Include a concise 70-120 word 'passage' field and ask a factual, inference, tone, or contextual vocabulary question."
        if chosen_topic == "Reading Comprehension"
        else "Set 'passage' to null unless the question truly requires a short passage."
    )

    prompt = (
        f"Generate ONE high-quality, completely unambiguous multiple-choice question for competitive placement exams.\n"
        f"Topic: {chosen_topic}\n"
        f"Difficulty: {difficulty}\n"
        f"Company style tag: {company_instruction}\n"
        f"{passage_rule}\n"
        "Requirements:\n"
        "- Exactly ONE unambiguously correct option among A, B, C, and D.\n"
        "- Avoid trick errors or grammatically debatable answers.\n"
        "- Provide a crisp 'explanation' for why the correct option is right.\n"
        "- Provide reason_a, reason_b, reason_c, reason_d explaining why each option is correct or incorrect.\n"
        "- Provide a short 'shortcut_tip' for solving similar exam questions quickly."
    )
    parsed: GeminiMCQSchema = _generate_structured(prompt, GeminiMCQSchema)
    canonical_topic = resolve_topic_name(parsed.topic) or (resolved or parsed.topic)
    company_tag = parsed.company_tag if parsed.company_tag in TARGET_COMPANIES else (
        company if company in TARGET_COMPANIES else "Infosys"
    )
    question_dict = {
        "id": f"ai-{uuid.uuid4().hex[:10]}",
        "topic": canonical_topic,
        "difficulty": difficulty,
        "company_tag": company_tag,
        "passage": parsed.passage if parsed.passage and parsed.passage.strip().lower() != "null" else None,
        "question": parsed.question.strip(),
        "options": {
            "A": parsed.option_a.strip(),
            "B": parsed.option_b.strip(),
            "C": parsed.option_c.strip(),
            "D": parsed.option_d.strip(),
        },
        "correct_option": parsed.correct_option,
        "explanation": parsed.explanation.strip(),
        "option_reasons": {
            "A": parsed.reason_a.strip(),
            "B": parsed.reason_b.strip(),
            "C": parsed.reason_c.strip(),
            "D": parsed.reason_d.strip(),
        },
        "shortcut_tip": parsed.shortcut_tip.strip(),
    }
    return question_dict, is_weak_drill


def generate_gemini_note(
    raw_text: str,
    topic_hint: str | None = None,
    clarification_reply: str | None = None,
) -> tuple[str, list[str], str, str, NoteStructured | None]:
    """Returns (status, clarification_questions, topic_name, category_topic, structured_note)."""
    context_parts = [f"User input:\n\"\"\"\n{raw_text.strip()}\n\"\"\""]
    if topic_hint:
        context_parts.append(f"Topic hint from user: {topic_hint}")
    if clarification_reply:
        context_parts.append(f"User clarification reply:\n\"\"\"\n{clarification_reply.strip()}\n\"\"\"")

    prompt = (
        "Convert the user's grammar rule, concept, topic, explanation, or study points into structured study notes.\n"
        "STRICT RULES:\n"
        "1. Do NOT remove any important information from the points provided.\n"
        "2. Correct grammatical errors in the user's text WITHOUT changing the intended meaning.\n"
        "3. If a point is ambiguous, unclear, contradictory, or missing essential context (and no clarification reply resolves it), "
        "set status='needs_clarification' and list 1 to 3 concise, specific 'clarification_questions' instead of inventing information.\n"
        "4. Otherwise set status='created' and fill ALL 8 sections accurately:\n"
        "   - definition (1. Definition)\n"
        "   - important_rules (2. Important Rules)\n"
        "   - examples (3. Examples — simple and placement-exam level)\n"
        "   - important_exceptions (4. Important Exceptions)\n"
        "   - exam_shortcuts (5. Exam Shortcuts)\n"
        "   - common_mistakes (6. Common Mistakes)\n"
        "   - quick_revision (7. Quick Revision)\n"
        "   - practice_questions (8. Practice Questions — 2 to 3 unambiguous MCQs with A/B/C/D, correct_option, explanation)\n"
        f"5. Set category_topic to the closest match from: {', '.join(TOPIC_NAMES)} (or 'General Grammar').\n\n"
        + "\n\n".join(context_parts)
    )
    parsed: GeminiNoteGenerationSchema = _generate_structured(prompt, GeminiNoteGenerationSchema)
    if parsed.status == "needs_clarification":
        questions = [q.strip() for q in parsed.clarification_questions if q.strip()]
        if not questions:
            questions = ["Could you clarify your intended grammar rule and share one quick example?"]
        return "needs_clarification", questions, "", "", None

    category_topic = resolve_topic_name(parsed.category_topic) or parsed.category_topic.strip() or "General Grammar"
    topic_name = parsed.topic_name.strip() or category_topic
    structured = NoteStructured(
        topic_name=topic_name,
        definition=parsed.definition.strip(),
        important_rules=[x.strip() for x in parsed.important_rules if x.strip()],
        examples=[x.strip() for x in parsed.examples if x.strip()],
        important_exceptions=[x.strip() for x in parsed.important_exceptions if x.strip()],
        exam_shortcuts=[x.strip() for x in parsed.exam_shortcuts if x.strip()],
        common_mistakes=[x.strip() for x in parsed.common_mistakes if x.strip()],
        quick_revision=[x.strip() for x in parsed.quick_revision if x.strip()],
        practice_questions=parsed.practice_questions,
    )
    return "created", [], topic_name, category_topic, structured


def generate_gemini_chat(
    *,
    message: str,
    company: str | None,
    history: list[ChatMessage],
    weak_topics: list[TopicStat],
    score_attempted: int,
    score_accuracy: float,
) -> ChatResponse:
    client = _get_client()
    model = get_gemini_model()

    weak_summary = ", ".join(f"{w.topic} ({w.accuracy}%)" for w in weak_topics[:5]) or "None yet"
    target = company if company and company != "All" else "Infosys, Capgemini, Cognizant, TCS, Wipro, and Accenture"
    system_instruction = (
        f"{SYSTEM_ROLE}\n"
        f"Target exams: {target}.\n"
        f"Student stats: {score_attempted} questions attempted, {score_accuracy}% accuracy.\n"
        f"Weak topics: {weak_summary}.\n"
        "IMPORTANT: If the student asks for an MCQ quiz question directly in chat, present only ONE question with A/B/C/D options and NEVER reveal the answer before they attempt it. "
        "Keep responses crisp, well-formatted in Markdown, and exam-oriented."
    )

    transcript_lines = []
    for item in history[-8:]:
        role_label = "Student" if item.role == "user" else "Assistant"
        transcript_lines.append(f"{role_label}: {item.content}")
    transcript_lines.append(f"Student: {message}")
    full_prompt = "\n\n".join(transcript_lines)

    response = client.models.generate_content(
        model=model,
        contents=full_prompt,
        config={
            "system_instruction": system_instruction,
            "temperature": 0.5,
        },
    )
    reply_text = (response.text or "").strip() or "I couldn't generate a response just now. Please try rephrasing your question."

    lower = message.lower()
    suggested_action: SuggestedAction | None = None
    if any(k in lower for k in ("note", "summarize", "summarise", "convert")):
        suggested_action = SuggestedAction(label="Open Note Studio", tab="notes", prefill_text=message)
    elif any(k in lower for k in ("weak", "drill")):
        suggested_action = SuggestedAction(label="Drill Weak Topics", tab="quiz", topic="Weak Topics")
    elif any(k in lower for k in ("quiz", "mcq", "practice")):
        suggested_action = SuggestedAction(label="Open MCQ Practice", tab="quiz", topic="Mixed")

    return ChatResponse(
        reply=reply_text,
        intent="ai_tutor",
        suggested_action=suggested_action,
        source="gemini",
    )


def safe_gemini_available() -> bool:
    return is_gemini_configured()


def test_gemini_connection() -> dict:
    """Send a tiny ping to Gemini to verify key, model, and connectivity without exposing secrets."""
    model = get_gemini_model()
    if not is_gemini_configured():
        return {
            "ok": False,
            "status": "missing_key",
            "model": model,
            "latency_ms": None,
            "message": "No GEMINI_API_KEY is configured in .env. Running in Offline Mode.",
        }
    started = time.perf_counter()
    try:
        client = _get_client()
        response = client.models.generate_content(
            model=model,
            contents="Reply with exactly: OK",
            config={"temperature": 0.0},
        )
        latency_ms = int((time.perf_counter() - started) * 1000)
        reply = (response.text or "").strip()[:40]
        return {
            "ok": True,
            "status": "connected",
            "model": model,
            "latency_ms": latency_ms,
            "message": f"Connected to {model} ({latency_ms} ms). Reply: {reply or 'OK'}",
        }
    except Exception as exc:
        latency_ms = int((time.perf_counter() - started) * 1000)
        err_text = str(exc)
        low = err_text.lower()
        # Ensure we never reflect the API key back in any diagnostic text
        key = get_gemini_api_key()
        if key:
            err_text = err_text.replace(key, "[REDACTED]")

        if "api_key_invalid" in low or "api key not valid" in low or "401" in low or "403" in low:
            status = "invalid_key"
            msg = "Google rejected the API key (check GEMINI_API_KEY in .env)."
        elif "404" in low or "not found" in low or "no longer available" in low:
            status = "model_not_found"
            msg = f"Model '{model}' is unavailable for this key. Try GEMINI_MODEL=gemini-3.5-flash-lite in .env."
        elif "429" in low or "quota" in low or "resource_exhausted" in low:
            status = "quota_exceeded"
            msg = "Rate limit or quota exceeded for this Gemini API key."
        elif "getaddrinfo" in low or "connect" in low or "timeout" in low or "network" in low:
            status = "network_error"
            msg = "Could not reach Google Gemini servers. Check your internet connection."
        else:
            status = "error"
            msg = f"Gemini check failed ({type(exc).__name__})."
        return {
            "ok": False,
            "status": status,
            "model": model,
            "latency_ms": latency_ms,
            "message": msg,
        }
