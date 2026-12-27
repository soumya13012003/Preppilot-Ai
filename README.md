# PrepPilot AI — Personal Exam Preparation Agent

A full-stack **FastAPI + SQLite + Modern Web UI** personal exam preparation agent designed for competitive placement examinations: **Infosys, Capgemini, Cognizant, TCS, Wipro, and Accenture**.

Works **immediately out of the box** in **Offline Built-in Mode** (all 16 grammar lessons, 64 verified placement MCQs, weak-topic tracking, and Markdown note creation) and seamlessly upgrades when you add a **Google Gemini API key** to `.env`.

## Features

- **Module A — Grammar Learning (16 Topics)**  
  Simple English explanations, grammatical rules, annotated examples, common exam mistakes (wrong vs. correct), solving shortcuts, and company-aware exam tips for:
  - *Core Grammar:* Parts of Speech, Tenses, Subject-Verb Agreement, Articles, Prepositions, Conjunctions, Active and Passive Voice, Direct and Indirect Speech
  - *Exam Formats:* Error Detection, Sentence Improvement, Sentence Rearrangement, Fill in the Blanks
  - *Verbal Ability:* Reading Comprehension, Vocabulary and Synonyms, Antonyms, Idioms and Phrases
- **Module B — Interactive MCQ Practice**  
  - One MCQ at a time with options `A`, `B`, `C`, `D` (keyboard shortcuts: `A`–`D` + `Enter`).
  - **Spoiler-free by architecture:** `/api/quiz/next` strips answers and explanations on the backend until you submit via `/api/quiz/answer`.
  - Option-by-option breakdown, exam shortcut tip, live session/overall score, streaks, and **automatic weak-topic tracking** with one-click **Weak Topics Drill** mode.
  - Difficulty levels: `Easy`, `Medium`, `Hard`, `Placement Exam Level`.
- **Module C — Automatic Study Note Creation**  
  - Converts your raw rules, concepts, or points into the exact **8-section study note format**:
    1. Definition · 2. Important Rules · 3. Examples · 4. Important Exceptions · 5. Exam Shortcuts · 6. Common Mistakes · 7. Quick Revision · 8. Practice Questions (interactive & spoiler-free in UI, collapsible `<details>` answer key in exported `.md`!)
  - Asks **clarifying questions** instead of inventing information when your input is ambiguous or incomplete.
  - Automatically saves notes to **SQLite** (`data/exam_prep.db`) and exports formatted `.md` files to **`notes/`**.
- **AI Tutor Chat & Dashboard**  
  - Live progress dashboard, 16-topic mastery bars, recent attempt history, dark/light theme, and conversational tutor routing.

## Quick Start (Windows PowerShell)

1. **Create a virtual environment & install dependencies**
   ```powershell
   python -m venv .venv
   .\.venv\Scripts\python.exe -m pip install -r requirements.txt
   ```
2. **Optional — Enable Google Gemini AI**
   ```powershell
   Copy-Item .env.example .env
   ```
   Open `.env` and set:
   ```env
   GEMINI_API_KEY=your_gemini_api_key_here
   GEMINI_MODEL=gemini-3.5-flash-lite
   ```
   *(Skip this step to run in full Offline Built-in Mode — no API key needed.)*
3. **Run the server**
   ```powershell
   .\.venv\Scripts\python.exe -m uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload
   ```
   Or double-click `start.bat`.
4. **Open in your browser:** `http://127.0.0.1:8000`

## Running Tests

```powershell
.\.venv\Scripts\python.exe -m pytest -v
```

## Deploy to Render

This repo includes [render.yaml](render.yaml) for one-click Blueprint deployment on Render's free tier:

1. Push your repo to GitHub (never commit `.env`).
2. In Render Dashboard, click **New +** → **Blueprint** and connect your GitHub repository.
3. Fill in the prompted environment variables:
   - `GEMINI_API_KEY` — your Google Gemini API key
   - `APP_PASSWORD` — strong password to protect your deployed app and API quota *(leave blank locally; when set, HTTP Basic Auth protects all routes except `/api/health`)*
   - `APP_USERNAME` — defaults to `admin`
   - `GEMINI_MODEL` — defaults to `gemini-3.5-flash-lite`
4. Click **Apply** and wait for the deploy to turn **Live**.

> **Free-tier notes:** Render free web services sleep after ~15 minutes of inactivity and use ephemeral local storage (SQLite stats and `notes/*.md` reset on restart/redeploy). Download important notes with **Download .md**, or upgrade to a paid Render plan with a Persistent Disk mounted at `/var/data` and set `EXAM_PREP_DB_PATH=/var/data/exam_prep.db` and `EXAM_PREP_NOTES_DIR=/var/data/notes`.

## Project Structure

```text
Ai-Agent/
├── app/
│   ├── main.py              # FastAPI routes & static file serving
│   ├── config.py            # Topics, companies, difficulties, env settings
│   ├── database.py          # SQLite schema, scoring, weak-topic tracking, notes CRUD
│   ├── schemas.py           # Pydantic API & Gemini structured-output schemas
│   ├── gemini_service.py    # Google GenAI SDK integration with graceful offline fallback
│   ├── notes_exporter.py    # Safe Markdown renderer & file sync (notes/*.md)
│   ├── offline_lessons.py   # Complete built-in Module A lessons for all 16 topics
│   ├── offline_questions.py # 64 verified placement-level MCQs across all 16 topics
│   └── offline_engine.py    # Offline selector, ambiguity detector, note builder, tutor router
├── static/
│   ├── index.html
│   ├── styles.css
│   └── app.js
├── tests/
│   └── test_app.py
├── data/                    # Runtime SQLite database (auto-created)
├── notes/                   # Exported Markdown study notes (auto-created)
├── requirements.txt
├── .env.example
└── start.bat
```
