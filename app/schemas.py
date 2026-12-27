from __future__ import annotations

from typing import Literal
from pydantic import BaseModel, Field

OptionLetter = Literal["A", "B", "C", "D"]


class TopicInfo(BaseModel):
    id: str
    name: str
    category: str
    short_desc: str


class ExampleItem(BaseModel):
    sentence: str
    note: str


class MistakeItem(BaseModel):
    wrong: str
    correct: str
    reason: str


class LessonContent(BaseModel):
    topic: str
    category: str
    simple_explanation: str
    rules: list[str]
    examples: list[ExampleItem]
    common_mistakes: list[MistakeItem]
    shortcuts: list[str]
    exam_tips: list[str]
    company_focus: str | None = None
    source: Literal["offline", "gemini"] = "offline"
    warning: str | None = None


class QuizNextRequest(BaseModel):
    topic: str = Field(default="Mixed", description="Topic name/id, 'Mixed', or 'Weak Topics'")
    difficulty: str = Field(default="Placement Exam Level")
    company: str | None = Field(default=None)
    session_id: str | None = Field(default=None)
    prefer_ai: bool = Field(default=True)


class QuizQuestionPublic(BaseModel):
    """Strictly omits correct_option and explanations until after submission."""

    instance_id: str
    question_id: str
    topic: str
    difficulty: str
    company_tag: str
    passage: str | None = None
    question: str
    options: dict[str, str]
    source: Literal["offline", "gemini"]
    is_weak_topic_drill: bool = False
    warning: str | None = None


class QuizAnswerRequest(BaseModel):
    instance_id: str
    selected_option: OptionLetter
    session_id: str | None = None


class OptionFeedback(BaseModel):
    option: OptionLetter
    text: str
    is_correct: bool
    is_selected: bool
    reason: str


class ScoreSummary(BaseModel):
    attempted: int
    correct: int
    incorrect: int
    accuracy: float
    current_streak: int
    best_streak: int
    session_attempted: int
    session_correct: int
    session_accuracy: float


class TopicStat(BaseModel):
    topic: str
    category: str
    attempted: int
    correct: int
    incorrect: int
    accuracy: float
    current_streak: int
    is_weak: bool
    needs_review: bool
    last_practiced_at: str | None = None


class QuizAnswerResponse(BaseModel):
    instance_id: str
    topic: str
    difficulty: str
    company_tag: str
    question: str
    selected_option: OptionLetter
    correct_option: OptionLetter
    is_correct: bool
    explanation: str
    option_feedback: list[OptionFeedback]
    shortcut_tip: str
    score_summary: ScoreSummary
    topic_stat: TopicStat
    weak_topics: list[TopicStat]
    recommended_next_topic: str | None = None


class AttemptRecord(BaseModel):
    id: int
    topic: str
    difficulty: str
    company_tag: str
    selected_option: str
    correct_option: str
    is_correct: bool
    answered_at: str


class DashboardResponse(BaseModel):
    ai_configured: bool
    gemini_model: str
    mode_label: str
    target_company: str
    score_summary: ScoreSummary
    topic_stats: list[TopicStat]
    weak_topics: list[TopicStat]
    recent_attempts: list[AttemptRecord]
    notes_count: int
    offline_bank_count: int


class NotePracticeMCQ(BaseModel):
    question: str
    option_a: str
    option_b: str
    option_c: str
    option_d: str
    correct_option: OptionLetter
    explanation: str


class NoteStructured(BaseModel):
    topic_name: str
    definition: str
    important_rules: list[str]
    examples: list[str]
    important_exceptions: list[str]
    exam_shortcuts: list[str]
    common_mistakes: list[str]
    quick_revision: list[str]
    practice_questions: list[NotePracticeMCQ]


class NoteCreateRequest(BaseModel):
    raw_text: str = Field(..., min_length=1, max_length=15000)
    topic_hint: str | None = None
    clarification_reply: str | None = None
    previous_raw_text: str | None = None
    prefer_ai: bool = True


class NoteUpdateRequest(BaseModel):
    topic_name: str
    category_topic: str | None = None
    definition: str
    important_rules: list[str]
    examples: list[str]
    important_exceptions: list[str]
    exam_shortcuts: list[str]
    common_mistakes: list[str]
    quick_revision: list[str]
    practice_questions: list[NotePracticeMCQ] = Field(default_factory=list)


class NoteRecord(BaseModel):
    id: int
    slug: str
    topic_name: str
    category_topic: str
    source_raw_text: str
    structured_data: NoteStructured
    markdown_path: str
    markdown_content: str
    source_mode: Literal["offline", "gemini", "manual"]
    created_at: str
    updated_at: str


class NoteCreateResponse(BaseModel):
    status: Literal["created", "needs_clarification"]
    clarification_questions: list[str] = Field(default_factory=list)
    note: NoteRecord | None = None
    source: Literal["offline", "gemini"] = "offline"
    warning: str | None = None


class ChatMessage(BaseModel):
    role: Literal["user", "assistant"]
    content: str


class ChatRequest(BaseModel):
    message: str = Field(..., min_length=1, max_length=6000)
    company: str | None = None
    history: list[ChatMessage] = Field(default_factory=list)


class SuggestedAction(BaseModel):
    label: str
    tab: Literal["dashboard", "learn", "quiz", "notes", "tutor"]
    topic: str | None = None
    difficulty: str | None = None
    prefill_text: str | None = None


class ChatResponse(BaseModel):
    reply: str
    intent: str
    suggested_action: SuggestedAction | None = None
    source: Literal["offline", "gemini"] = "offline"
    warning: str | None = None


class PreferencesUpdateRequest(BaseModel):
    target_company: str


# --- Gemini structured-output schemas (avoid free-form dict fields) ---

class GeminiLessonSchema(BaseModel):
    simple_explanation: str
    rules: list[str]
    examples: list[ExampleItem]
    common_mistakes: list[MistakeItem]
    shortcuts: list[str]
    exam_tips: list[str]


class GeminiMCQSchema(BaseModel):
    topic: str
    difficulty: str
    company_tag: str
    passage: str | None = Field(default=None, description="Short passage only for Reading Comprehension.")
    question: str
    option_a: str
    option_b: str
    option_c: str
    option_d: str
    correct_option: OptionLetter
    explanation: str
    reason_a: str
    reason_b: str
    reason_c: str
    reason_d: str
    shortcut_tip: str


class GeminiNoteGenerationSchema(BaseModel):
    status: Literal["created", "needs_clarification"]
    clarification_questions: list[str] = Field(
        default_factory=list,
        description="Specific questions when user input is ambiguous, incomplete, or contradictory.",
    )
    topic_name: str = ""
    category_topic: str = Field(
        default="General Grammar",
        description="Best matching topic name from the 16 exam topics, or General Grammar.",
    )
    definition: str = ""
    important_rules: list[str] = Field(default_factory=list)
    examples: list[str] = Field(default_factory=list)
    important_exceptions: list[str] = Field(default_factory=list)
    exam_shortcuts: list[str] = Field(default_factory=list)
    common_mistakes: list[str] = Field(default_factory=list)
    quick_revision: list[str] = Field(default_factory=list)
    practice_questions: list[NotePracticeMCQ] = Field(default_factory=list)
