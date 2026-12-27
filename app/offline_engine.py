from __future__ import annotations

import random
import re

from app.config import GRAMMAR_TOPICS, TOPIC_BY_ID, TOPIC_BY_NAME
from app.offline_lessons import OFFLINE_LESSONS
from app.offline_questions import OFFLINE_QUESTIONS
from app.schemas import (
    ChatResponse,
    ExampleItem,
    LessonContent,
    MistakeItem,
    NotePracticeMCQ,
    NoteStructured,
    SuggestedAction,
    TopicStat,
)

TOPIC_KEYWORDS: dict[str, tuple[str, ...]] = {
    "Parts of Speech": ("noun", "pronoun", "verb", "adjective", "adverb", "interjection", "uncountable", "part of speech", "parts of speech", "linking verb", "modifier"),
    "Tenses": ("tense", "past", "present", "future", "since", "for", "ago", "perfect", "continuous", "conditional", "stative", "v2", "v3"),
    "Subject-Verb Agreement": ("subject", "agreement", "singular", "plural", "neither", "either", "along with", "as well as", "each", "number of", "collective"),
    "Articles": ("article", "vowel sound", "consonant sound", "zero article", "superlative", "mba", "university", "honest", "hour"),
    "Prepositions": ("preposition", "comply", "abide", "adhere", "senior to", "prefer", "cope", "discuss", "between", "among", "beside", "besides"),
    "Conjunctions": ("conjunction", "correlative", "fanboys", "no sooner", "hardly", "scarcely", "although", "though", "unless", "until", "lest", "parallel"),
    "Active and Passive Voice": ("active", "passive", "voice", "being", "been", "by whom", "imperative"),
    "Direct and Indirect Speech": ("direct", "indirect", "speech", "reported", "narration", "backshift", "tomorrow", "yesterday", "universal truth"),
    "Error Detection": ("error", "spotting", "redundancy", "return back", "revert back", "dangling"),
    "Sentence Improvement": ("improvement", "replace", "underlined", "bracketed", "gerund", "look forward to", "that of", "high time"),
    "Sentence Rearrangement": ("rearrangement", "para-jumble", "parajumble", "pqrs", "sequence", "jumbled", "opener", "mandatory pair"),
    "Fill in the Blanks": ("blank", "cloze", "collocation", "polarity", "double blank"),
    "Reading Comprehension": ("reading", "comprehension", "passage", "inference", "tone", "main idea", "author"),
    "Vocabulary and Synonyms": ("vocabulary", "synonym", "meaning", "root word", "prefix", "suffix", "ubiquitous", "pragmatic", "ephemeral"),
    "Antonyms": ("antonym", "opposite", "verbose", "concise", "candid", "evasive", "alleviate", "aggravate"),
    "Idioms and Phrases": ("idiom", "phrase", "phrasal verb", "break the ice", "put off", "call off", "cut corners", "drawing board"),
}


def resolve_topic_name(topic: str | None) -> str | None:
    if not topic:
        return None
    cleaned = topic.strip()
    if cleaned.lower() in {"mixed", "all", "weak topics", "weak"}:
        return None
    if cleaned.lower() in TOPIC_BY_ID:
        return TOPIC_BY_ID[cleaned.lower()]["name"]
    if cleaned.lower() in TOPIC_BY_NAME:
        return TOPIC_BY_NAME[cleaned.lower()]["name"]
    for t in GRAMMAR_TOPICS:
        if cleaned.lower() in t["name"].lower() or t["name"].lower() in cleaned.lower():
            return t["name"]
    return None


def detect_best_topic(text: str, topic_hint: str | None = None) -> str | None:
    resolved_hint = resolve_topic_name(topic_hint)
    if resolved_hint:
        return resolved_hint

    lower = text.lower()
    # Direct topic name match first
    for t in GRAMMAR_TOPICS:
        if t["name"].lower() in lower:
            return t["name"]

    best_topic: str | None = None
    best_score = 0
    for topic_name, keywords in TOPIC_KEYWORDS.items():
        score = sum(1 for kw in keywords if kw in lower)
        if score > best_score:
            best_score = score
            best_topic = topic_name
    return best_topic if best_score > 0 else None


def get_offline_lesson(topic_name: str, company: str | None = None) -> LessonContent:
    resolved = resolve_topic_name(topic_name) or GRAMMAR_TOPICS[0]["name"]
    data = OFFLINE_LESSONS[resolved]
    company_focus = company if company and company != "All" else None
    tips = list(data["exam_tips"])
    if company_focus:
        tips.append(
            f"{company_focus} focus: aim to solve {resolved} MCQs in under 40 seconds by applying the shortcuts above before double-checking edge cases."
        )
    return LessonContent(
        topic=resolved,
        category=data["category"],
        simple_explanation=data["simple_explanation"],
        rules=list(data["rules"]),
        examples=[ExampleItem(**e) for e in data["examples"]],
        common_mistakes=[MistakeItem(**m) for m in data["common_mistakes"]],
        shortcuts=list(data["shortcuts"]),
        exam_tips=tips,
        company_focus=company_focus,
        source="offline",
    )


def select_offline_question(
    *,
    topic: str,
    difficulty: str,
    company: str | None,
    seen_ids: set[str],
    weak_candidates: list[TopicStat],
) -> tuple[dict, bool]:
    """Selects the best matching offline MCQ, returning (question_dict, is_weak_topic_drill)."""
    normalized_topic = topic.strip().lower()
    is_weak_drill = normalized_topic in {"weak topics", "weak"}
    pool = list(OFFLINE_QUESTIONS)

    if is_weak_drill:
        if weak_candidates:
            target_names = [w.topic for w in weak_candidates]
            weak_pool = [q for q in pool if q["topic"] in target_names]
            if weak_pool:
                pool = weak_pool
        else:
            is_weak_drill = False
    else:
        resolved = resolve_topic_name(topic)
        if resolved:
            topic_pool = [q for q in pool if q["topic"] == resolved]
            if topic_pool:
                pool = topic_pool

    company_filter = company.strip() if company and company.strip() != "All" else None

    def pick_tier(candidates: list[dict]) -> dict | None:
        if not candidates:
            return None
        unseen = [q for q in candidates if q["id"] not in seen_ids]
        return random.choice(unseen if unseen else candidates)

    # Tier 1: topic + difficulty + company
    if company_filter:
        chosen = pick_tier([q for q in pool if q["difficulty"] == difficulty and q["company_tag"] == company_filter])
        if chosen and chosen["id"] not in seen_ids:
            return chosen, is_weak_drill

    # Tier 2: topic + difficulty (unseen first)
    diff_pool = [q for q in pool if q["difficulty"] == difficulty]
    unseen_diff = [q for q in diff_pool if q["id"] not in seen_ids]
    if unseen_diff:
        return random.choice(unseen_diff), is_weak_drill

    # Tier 3: topic + any difficulty (unseen first, so users get fresh questions)
    unseen_topic = [q for q in pool if q["id"] not in seen_ids]
    if unseen_topic:
        return random.choice(unseen_topic), is_weak_drill

    # Tier 4: repeat matching difficulty if available, else any from pool
    if diff_pool:
        return random.choice(diff_pool), is_weak_drill
    return random.choice(pool), is_weak_drill


def _polish_line(text: str) -> str:
    """Clean light grammar/spacing/capitalization without changing the intended meaning."""
    line = re.sub(r"\s+", " ", text.strip().lstrip("-*•").strip())
    if not line:
        return ""
    line = re.sub(r"\bi\b", "I", line)
    if line[0].islower():
        line = line[0].upper() + line[1:]
    if line[-1] not in ".!?":
        line += "."
    return line


def _split_user_points(raw_text: str) -> list[str]:
    chunks = re.split(r"[\r\n]+|(?<=[.!?])\s+(?=[A-Z0-9])", raw_text.strip())
    return [c.strip() for c in chunks if c.strip()]


def detect_ambiguity(raw_text: str, clarification_reply: str | None = None) -> list[str]:
    """Return clarifying questions if user input is too vague or ambiguous."""
    if clarification_reply and clarification_reply.strip():
        return []

    cleaned = raw_text.strip()
    words = re.findall(r"[A-Za-z0-9']+", cleaned)
    lower = cleaned.lower()

    # If user just typed one of the 16 exact topic names (e.g., "Articles"), ask what scope/points they want
    # OR let them generate notes? Wait: short ambiguous fragments should ask!
    questions: list[str] = []

    if len(words) < 4:
        questions.append(
            f"Could you share more detail about \"{cleaned}\"—for example, which exact grammar rule or usage point you want included?"
        )
        questions.append(
            "Do you have an example sentence (correct or incorrect) that you want converted into these notes?"
        )
        return questions

    vague_patterns = [
        r"^(use|put|add|avoid|change|fix)\s+(it|this|that|them|those|these)\b",
        r"\b(same rule|above rule|this rule|that rule|as discussed)\b",
        r"\b(etc\.?|\.\.\.)$",
    ]
    if any(re.search(pat, lower) for pat in vague_patterns) and len(words) < 16:
        questions.append(
            "Your point refers to an unspecified term (such as 'it', 'this', or 'same rule'). Which exact grammar structure or word does it refer to?"
        )
        questions.append(
            "Could you clarify the context or give one quick example so I preserve your exact intended meaning?"
        )

    if len(words) < 10 and not detect_best_topic(cleaned):
        if not questions:
            questions.append(
                "Which grammar topic or exam section does this point belong to (e.g., Tenses, Prepositions, Subject-Verb Agreement)?"
            )
            questions.append(
                "Could you confirm whether this is a general rule, an exception, or a common mistake to avoid?"
            )

    return questions


def build_offline_note(
    raw_text: str,
    topic_hint: str | None = None,
    clarification_reply: str | None = None,
) -> tuple[str, str, NoteStructured]:
    combined_raw = raw_text.strip()
    if clarification_reply and clarification_reply.strip():
        combined_raw = f"{combined_raw}\n\nClarification: {clarification_reply.strip()}"

    matched_topic = detect_best_topic(combined_raw, topic_hint)
    category_topic = matched_topic or (resolve_topic_name(topic_hint) or "General Grammar")
    topic_lesson = OFFLINE_LESSONS.get(matched_topic) if matched_topic else None

    points = _split_user_points(combined_raw)
    polished_points = [_polish_line(p) for p in points if _polish_line(p)]

    user_examples: list[str] = []
    user_exceptions: list[str] = []
    user_mistakes: list[str] = []
    user_rules: list[str] = []

    for p in polished_points:
        pl = p.lower()
        if any(k in pl for k in ("exception", "except", "however", "unless", "special case", "never use", "do not backshift")):
            user_exceptions.append(p)
        elif any(k in pl for k in ("wrong", "incorrect", "mistake", "avoid", "not '", "instead of")):
            user_mistakes.append(p)
        elif any(k in pl for k in ("e.g.", "example", "for instance", "->", "ex:")):
            user_examples.append(p)
        else:
            user_rules.append(p)

    # Preserve every user point inside Important Rules or its dedicated section
    if not user_rules and polished_points:
        user_rules.append(polished_points[0])

    # Determine concise, meaningful topic title
    if topic_hint and resolve_topic_name(topic_hint):
        topic_name = resolve_topic_name(topic_hint) or category_topic
    elif matched_topic:
        topic_name = f"{matched_topic} — Study Notes"
    else:
        first_words = re.findall(r"[A-Za-z0-9'-]+", raw_text)[:6]
        topic_name = " ".join(first_words).strip().title() or "Grammar Study Note"

    # 1. Definition
    if topic_lesson:
        definition = topic_lesson["simple_explanation"]
    else:
        definition = polished_points[0] if polished_points else "Custom grammar study note based on your submitted points."

    # 2. Important Rules (user points ALWAYS preserved first!)
    important_rules = list(user_rules)
    if topic_lesson:
        for rule in topic_lesson["rules"][:4]:
            if rule not in important_rules:
                important_rules.append(rule)

    # 3. Examples
    examples = list(user_examples)
    if topic_lesson:
        for ex in topic_lesson["examples"][:3]:
            formatted = f"{ex['sentence']} ({ex['note']})"
            if formatted not in examples:
                examples.append(formatted)
    if not examples:
        examples.append("Add a simple example and an exam-level sentence matching the rules above.")

    # 4. Important Exceptions
    important_exceptions = list(user_exceptions)
    if topic_lesson and not important_exceptions:
        # Derive notable exceptions from rules/mistakes
        for m in topic_lesson["common_mistakes"][:2]:
            important_exceptions.append(f"Watch out: {m['reason']}")
    if not important_exceptions:
        important_exceptions.append("No extra exceptions supplied—add special cases as you encounter them in MCQs.")

    # 5. Exam Shortcuts
    exam_shortcuts = list(topic_lesson["shortcuts"]) if topic_lesson else [
        "Highlight signal words (time markers, prepositions, or conjunction pairs) before checking options.",
        "Eliminate clearly ungrammatical choices first, then compare meaning and tone.",
    ]

    # 6. Common Mistakes
    common_mistakes = list(user_mistakes)
    if topic_lesson:
        for m in topic_lesson["common_mistakes"]:
            common_mistakes.append(f"Wrong: \"{m['wrong']}\" -> Correct: \"{m['correct']}\" ({m['reason']})")
    if not common_mistakes:
        common_mistakes.append("Double-check for literal translations and redundant wording in formal placement MCQs.")

    # 7. Quick Revision
    quick_revision = [f"Key point: {p}" for p in polished_points[:3]]
    if topic_lesson:
        quick_revision.extend(topic_lesson["shortcuts"][:2])
    if not quick_revision:
        quick_revision.append("Review the rules and examples above, then attempt the practice MCQs below.")

    # 8. Practice Questions (from matched topic bank)
    practice_questions: list[NotePracticeMCQ] = []
    if matched_topic:
        topic_qs = [q for q in OFFLINE_QUESTIONS if q["topic"] == matched_topic][:2]
        for q in topic_qs:
            practice_questions.append(
                NotePracticeMCQ(
                    question=q["question"],
                    option_a=q["options"]["A"],
                    option_b=q["options"]["B"],
                    option_c=q["options"]["C"],
                    option_d=q["options"]["D"],
                    correct_option=q["correct_option"],
                    explanation=q["explanation"],
                )
            )
    else:
        for q in OFFLINE_QUESTIONS[:2]:
            practice_questions.append(
                NotePracticeMCQ(
                    question=q["question"],
                    option_a=q["options"]["A"],
                    option_b=q["options"]["B"],
                    option_c=q["options"]["C"],
                    option_d=q["options"]["D"],
                    correct_option=q["correct_option"],
                    explanation=q["explanation"],
                )
            )

    structured = NoteStructured(
        topic_name=topic_name,
        definition=definition,
        important_rules=important_rules,
        examples=examples,
        important_exceptions=important_exceptions,
        exam_shortcuts=exam_shortcuts,
        common_mistakes=common_mistakes,
        quick_revision=quick_revision,
        practice_questions=practice_questions,
    )
    return topic_name, category_topic, structured


def offline_tutor_reply(message: str, weak_topics: list[TopicStat]) -> ChatResponse:
    text = message.strip()
    lower = text.lower()
    detected_topic = detect_best_topic(text)

    if any(k in lower for k in ("weak", "score", "progress", "mistake", "track", "accuracy")):
        if weak_topics:
            names = ", ".join(f"{w.topic} ({w.accuracy}%)" for w in weak_topics[:3])
            return ChatResponse(
                reply=(
                    f"Right now, your top weak topics are: **{names}**.\n\n"
                    "I recommend opening **MCQ Practice** in **Weak Topics** drill mode to turn those into strengths. "
                    "You can also review the shortcuts for each topic in **Learn Grammar**."
                ),
                intent="progress_check",
                suggested_action=SuggestedAction(
                    label="Drill Weak Topics",
                    tab="quiz",
                    topic="Weak Topics",
                    difficulty="Placement Exam Level",
                ),
                source="offline",
            )
        return ChatResponse(
            reply=(
                "You don't have any weak topics flagged yet! Take a few questions in **MCQ Practice** "
                "(try **Mixed** at **Placement Exam Level**) and I will automatically track every mistake "
                "and highlight topics needing extra drills."
            ),
            intent="progress_check",
            suggested_action=SuggestedAction(
                label="Start Mixed Quiz",
                tab="quiz",
                topic="Mixed",
                difficulty="Placement Exam Level",
            ),
            source="offline",
        )

    if any(k in lower for k in ("note", "summarize", "summarise", "convert", "save rule", "format this")):
        return ChatResponse(
            reply=(
                "I can convert your rules, points, or explanations into the exact **8-section study note format** "
                "(Definition, Important Rules, Examples, Exceptions, Shortcuts, Common Mistakes, Quick Revision, and Practice Questions) "
                "and export them automatically to a `.md` file in your `notes/` folder.\n\n"
                "Click below to open **Note Studio** with your text prefilled!"
            ),
            intent="note_creation",
            suggested_action=SuggestedAction(
                label="Create Structured Notes",
                tab="notes",
                topic=detected_topic,
                prefill_text=text,
            ),
            source="offline",
        )

    if any(k in lower for k in ("quiz", "mcq", "practice", "test me", "question")):
        topic_choice = detected_topic or "Mixed"
        difficulty = "Placement Exam Level"
        for lvl in ("easy", "medium", "hard"):
            if lvl in lower:
                difficulty = lvl.title()
                break
        return ChatResponse(
            reply=(
                f"Great! Let's jump into interactive **one-question-at-a-time** MCQ practice for **{topic_choice}** "
                f"at **{difficulty}** difficulty. Answers stay hidden until you submit your choice."
            ),
            intent="quiz_request",
            suggested_action=SuggestedAction(
                label=f"Practice {topic_choice}",
                tab="quiz",
                topic=topic_choice,
                difficulty=difficulty,
            ),
            source="offline",
        )

    if detected_topic and detected_topic in OFFLINE_LESSONS:
        lesson = OFFLINE_LESSONS[detected_topic]
        top_rules = "\n".join(f"- {r}" for r in lesson["rules"][:3])
        top_shortcut = lesson["shortcuts"][0]
        return ChatResponse(
            reply=(
                f"**{detected_topic}** — Quick Offline Summary:\n\n"
                f"{lesson['simple_explanation']}\n\n"
                f"**Top Rules:**\n{top_rules}\n\n"
                f"**Fast Shortcut:** {top_shortcut}\n\n"
                "*(Connect a `GEMINI_API_KEY` in `.env` for free-form AI explanations on custom sentences and doubts.)*"
            ),
            intent="learn_topic",
            suggested_action=SuggestedAction(
                label=f"Open {detected_topic} Lesson",
                tab="learn",
                topic=detected_topic,
            ),
            source="offline",
        )

    return ChatResponse(
        reply=(
            "I'm running in **Offline Mode** right now, so I handle all **16 grammar topics**, "
            "**64 verified placement MCQs**, **weak-topic tracking**, and **structured Markdown note creation** locally without any API key!\n\n"
            "Try asking things like:\n"
            "- *\"Teach me Subject-Verb Agreement\"*\n"
            "- *\"Quiz me on Prepositions (Hard)\"*\n"
            "- *\"What are my weak topics?\"*\n"
            "- *\"Convert this rule into notes: ...\"*\n\n"
            "Add `GEMINI_API_KEY` to `.env` anytime to unlock live AI tutoring, infinite MCQs, and custom sentence checks."
        ),
        intent="general_help",
        suggested_action=SuggestedAction(
            label="Explore Grammar Topics",
            tab="learn",
        ),
        source="offline",
    )
