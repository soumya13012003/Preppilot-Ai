from __future__ import annotations

import re
from pathlib import Path

from app.config import NOTES_DIR
from app.schemas import NoteStructured


def slugify_topic(title: str) -> str:
    """Create a safe filesystem slug containing only lowercase letters, digits, and hyphens."""
    cleaned = re.sub(r"[^a-zA-Z0-9\s-]", "", title).strip().lower()
    cleaned = re.sub(r"[\s_-]+", "-", cleaned).strip("-")
    return (cleaned[:64] or "study-note")


def _safe_note_path(slug: str, notes_dir: Path | None = None) -> Path:
    base = (notes_dir or NOTES_DIR).resolve()
    base.mkdir(parents=True, exist_ok=True)
    safe_slug = slugify_topic(slug)
    target = (base / f"{safe_slug}.md").resolve()
    if target.parent != base:
        raise ValueError("Invalid note file path.")
    return target


def render_note_markdown(note: NoteStructured, category_topic: str | None = None) -> str:
    lines: list[str] = [f"# {note.topic_name.strip()}"]
    if category_topic:
        lines.append("")
        lines.append(f"> **Category:** {category_topic}")

    lines.extend([
        "",
        "## 1. Definition",
        "",
        note.definition.strip() or "No definition provided yet.",
        "",
        "## 2. Important Rules",
        "",
    ])
    for rule in note.important_rules:
        lines.append(f"- {rule.strip()}")

    lines.extend(["", "## 3. Examples", ""])
    for ex in note.examples:
        lines.append(f"- {ex.strip()}")

    lines.extend(["", "## 4. Important Exceptions", ""])
    for exc in note.important_exceptions:
        lines.append(f"- {exc.strip()}")

    lines.extend(["", "## 5. Exam Shortcuts", ""])
    for shortcut in note.exam_shortcuts:
        lines.append(f"- {shortcut.strip()}")

    lines.extend(["", "## 6. Common Mistakes", ""])
    for mistake in note.common_mistakes:
        lines.append(f"- {mistake.strip()}")

    lines.extend(["", "## 7. Quick Revision", ""])
    for rev in note.quick_revision:
        lines.append(f"- {rev.strip()}")

    lines.extend(["", "## 8. Practice Questions", ""])
    if note.practice_questions:
        for idx, pq in enumerate(note.practice_questions, start=1):
            lines.append(f"**Q{idx}. {pq.question.strip()}**")
            lines.append(f"- A) {pq.option_a.strip()}")
            lines.append(f"- B) {pq.option_b.strip()}")
            lines.append(f"- C) {pq.option_c.strip()}")
            lines.append(f"- D) {pq.option_d.strip()}")
            lines.append("")

        lines.append("<details>")
        lines.append("<summary>Show Answer Key (Attempt first!)</summary>")
        lines.append("")
        for idx, pq in enumerate(note.practice_questions, start=1):
            lines.append(f"- **Q{idx}: {pq.correct_option}** — {pq.explanation.strip()}")
        lines.append("")
        lines.append("</details>")
    else:
        lines.append("_Add practice questions or generate them with Gemini AI._")

    lines.append("")
    return "\n".join(lines)


def write_note_markdown(slug: str, content: str, notes_dir: Path | None = None) -> Path:
    path = _safe_note_path(slug, notes_dir)
    path.write_text(content, encoding="utf-8")
    return path


def delete_note_markdown(slug: str, notes_dir: Path | None = None) -> None:
    try:
        path = _safe_note_path(slug, notes_dir)
        if path.exists() and path.is_file():
            path.unlink()
    except ValueError:
        return
