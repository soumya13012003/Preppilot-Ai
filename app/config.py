from __future__ import annotations

import os
from pathlib import Path
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / ".env")

DATA_DIR = BASE_DIR / "data"
NOTES_DIR = Path(os.getenv("EXAM_PREP_NOTES_DIR", str(BASE_DIR / "notes")))
STATIC_DIR = BASE_DIR / "static"

DB_PATH = Path(os.getenv("EXAM_PREP_DB_PATH", str(DATA_DIR / "exam_prep.db")))
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "").strip()
GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite").strip() or "gemini-3.5-flash-lite"

TARGET_COMPANIES: list[str] = [
    "Infosys",
    "Capgemini",
    "Cognizant",
    "TCS",
    "Wipro",
    "Accenture",
]

DIFFICULTY_LEVELS: list[str] = [
    "Easy",
    "Medium",
    "Hard",
    "Placement Exam Level",
]

GRAMMAR_TOPICS: list[dict[str, str]] = [
    {
        "id": "parts-of-speech",
        "name": "Parts of Speech",
        "category": "Core Grammar",
        "short_desc": "Nouns, pronouns, verbs, adjectives, adverbs, prepositions, conjunctions, and interjections.",
    },
    {
        "id": "tenses",
        "name": "Tenses",
        "category": "Core Grammar",
        "short_desc": "Past, present, and future forms across simple, continuous, perfect, and perfect continuous.",
    },
    {
        "id": "subject-verb-agreement",
        "name": "Subject-Verb Agreement",
        "category": "Core Grammar",
        "short_desc": "Matching verb number with singular, plural, collective, compound, and indefinite subjects.",
    },
    {
        "id": "articles",
        "name": "Articles",
        "category": "Core Grammar",
        "short_desc": "Correct use and omission of 'a', 'an', and 'the' based on sound, specificity, and rules.",
    },
    {
        "id": "prepositions",
        "name": "Prepositions",
        "category": "Core Grammar",
        "short_desc": "Time, place, direction, and fixed prepositional collocations heavily tested in placements.",
    },
    {
        "id": "conjunctions",
        "name": "Conjunctions",
        "category": "Core Grammar",
        "short_desc": "Coordinating, subordinating, and correlative connectors plus parallel structure.",
    },
    {
        "id": "active-passive-voice",
        "name": "Active and Passive Voice",
        "category": "Core Grammar",
        "short_desc": "Transforming statements, questions, modals, and imperatives between active and passive voice.",
    },
    {
        "id": "direct-indirect-speech",
        "name": "Direct and Indirect Speech",
        "category": "Core Grammar",
        "short_desc": "Backshifting tenses, pronouns, and time/place markers in reported speech.",
    },
    {
        "id": "error-detection",
        "name": "Error Detection",
        "category": "Exam Formats",
        "short_desc": "Spotting grammatical, structural, modifier, and usage errors in segmented sentences.",
    },
    {
        "id": "sentence-improvement",
        "name": "Sentence Improvement",
        "category": "Exam Formats",
        "short_desc": "Choosing the clearest, most grammatically accurate replacement for underlined clauses.",
    },
    {
        "id": "sentence-rearrangement",
        "name": "Sentence Rearrangement",
        "category": "Exam Formats",
        "short_desc": "Ordering jumbled sentences (para-jumbles) using logical links, pronouns, and chronology.",
    },
    {
        "id": "fill-in-the-blanks",
        "name": "Fill in the Blanks",
        "category": "Exam Formats",
        "short_desc": "Selecting contextually and grammatically exact words for single and double blanks.",
    },
    {
        "id": "reading-comprehension",
        "name": "Reading Comprehension",
        "category": "Verbal Ability",
        "short_desc": "Finding main idea, inference, tone, factual detail, and contextual vocabulary fast.",
    },
    {
        "id": "vocabulary-synonyms",
        "name": "Vocabulary and Synonyms",
        "category": "Verbal Ability",
        "short_desc": "Root words, prefixes, tone matching, and high-frequency placement synonyms.",
    },
    {
        "id": "antonyms",
        "name": "Antonyms",
        "category": "Verbal Ability",
        "short_desc": "Identifying exact contextual opposites by polarity, degree, and part of speech.",
    },
    {
        "id": "idioms-phrases",
        "name": "Idioms and Phrases",
        "category": "Verbal Ability",
        "short_desc": "Figurative expressions, phrasal verbs, and common workplace/exam idioms.",
    },
]

TOPIC_NAMES: list[str] = [t["name"] for t in GRAMMAR_TOPICS]
TOPIC_BY_ID: dict[str, dict[str, str]] = {t["id"]: t for t in GRAMMAR_TOPICS}
TOPIC_BY_NAME: dict[str, dict[str, str]] = {t["name"].lower(): t for t in GRAMMAR_TOPICS}


def is_gemini_configured() -> bool:
    """Re-read runtime env in case .env or environment was updated during tests."""
    return bool(os.getenv("GEMINI_API_KEY", "").strip() or GEMINI_API_KEY)


def get_gemini_api_key() -> str:
    return os.getenv("GEMINI_API_KEY", "").strip() or GEMINI_API_KEY


def get_gemini_model() -> str:
    return (os.getenv("GEMINI_MODEL", "").strip() or GEMINI_MODEL or "gemini-3.5-flash-lite")


def get_app_auth_credentials() -> tuple[str, str] | None:
    """Return (username, password) when APP_PASSWORD is set; None keeps local mode open."""
    password = os.getenv("APP_PASSWORD", "").strip()
    if not password:
        return None
    username = os.getenv("APP_USERNAME", "admin").strip() or "admin"
    return username, password
