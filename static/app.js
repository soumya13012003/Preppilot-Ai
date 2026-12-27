(() => {
  "use strict";

  const SESSION_KEY = "preppilot_session_id";
  const THEME_KEY = "preppilot_theme";

  let sessionId = localStorage.getItem(SESSION_KEY);
  if (!sessionId) {
    sessionId = "sess-" + Math.random().toString(36).slice(2, 12);
    localStorage.setItem(SESSION_KEY, sessionId);
  }

  const state = {
    meta: null,
    dashboard: null,
    activeTab: "dashboard",
    selectedTopicId: null,
    quiz: {
      currentQuestion: null,
      selectedOption: null,
      answered: false,
    },
    notes: [],
    selectedNote: null,
    pendingClarificationRaw: null,
    chatHistory: [],
  };

  // --- Utilities (XSS-safe) ---
  const $ = (id) => document.getElementById(id);

  function escapeHtml(str) {
    return String(str ?? "")
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;")
      .replace(/'/g, "&#39;");
  }

  function renderInlineMd(text) {
    let html = escapeHtml(text);
    html = html.replace(/\*\*([^*]+)\*\*/g, "<strong>$1</strong>");
    html = html.replace(/\*([^*]+)\*/g, "<em>$1</em>");
    html = html.replace(/`([^`]+)`/g, "<code>$1</code>");
    return html;
  }

  function renderSimpleMarkdown(md) {
    const lines = String(md ?? "").replace(/\r\n/g, "\n").split("\n");
    const out = [];
    let inList = false;

    for (const rawLine of lines) {
      const line = rawLine.trim();
      if (!line) {
        if (inList) {
          out.push("</ul>");
          inList = false;
        }
        continue;
      }
      if (line.startsWith("- ") || line.startsWith("* ")) {
        if (!inList) {
          out.push("<ul>");
          inList = true;
        }
        out.push(`<li>${renderInlineMd(line.slice(2))}</li>`);
      } else {
        if (inList) {
          out.push("</ul>");
          inList = false;
        }
        out.push(`<p>${renderInlineMd(line)}</p>`);
      }
    }
    if (inList) out.push("</ul>");
    return out.join("");
  }

  function toast(message, type = "info") {
    const container = $("toast-container");
    const el = document.createElement("div");
    el.className = `toast ${type}`;
    el.textContent = message;
    container.appendChild(el);
    setTimeout(() => {
      el.remove();
    }, 3400);
  }

  async function api(path, options = {}) {
    const resp = await fetch(path, {
      headers: { "Content-Type": "application/json", ...(options.headers || {}) },
      ...options,
    });
    if (!resp.ok) {
      let detail = `Request failed (${resp.status})`;
      try {
        const body = await resp.json();
        if (body && body.detail) detail = body.detail;
      } catch (_) {}
      throw new Error(detail);
    }
    return resp.json();
  }

  // --- Theme ---
  function initTheme() {
    const saved = localStorage.getItem(THEME_KEY) || "light";
    document.documentElement.setAttribute("data-theme", saved);
    $("theme-toggle-btn").textContent = saved === "dark" ? "Light Mode" : "Dark Mode";
  }

  function toggleTheme() {
    const cur = document.documentElement.getAttribute("data-theme") || "light";
    const next = cur === "dark" ? "light" : "dark";
    document.documentElement.setAttribute("data-theme", next);
    localStorage.setItem(THEME_KEY, next);
    $("theme-toggle-btn").textContent = next === "dark" ? "Light Mode" : "Dark Mode";
  }

  // --- Navigation ---
  function switchTab(tabName) {
    state.activeTab = tabName;
    document.querySelectorAll(".nav-item").forEach((btn) => {
      btn.classList.toggle("active", btn.dataset.tab === tabName);
    });
    document.querySelectorAll(".tab-panel").forEach((panel) => {
      panel.classList.toggle("active", panel.id === `tab-${tabName}`);
    });
    if (tabName === "dashboard") {
      refreshDashboard();
    } else if (tabName === "notes") {
      refreshNotes();
    }
  }

  // --- Bootstrap ---
  async function init() {
    initTheme();
    bindEvents();
    try {
      state.meta = await api("/api/meta");
      populateSelectors();
      updateModeIndicators();
      await Promise.all([refreshDashboard(), refreshNotes()]);
      if (state.meta.topics.length > 0) {
        state.selectedTopicId = state.meta.topics[0].id;
        renderTopicRail();
        await loadLesson(state.selectedTopicId, false);
      }
    } catch (err) {
      toast(`Failed to load app metadata: ${err.message}`, "error");
    }
  }

  function populateSelectors() {
    const { topics, companies, difficulties, target_company } = state.meta;

    // Global & Quiz company selects
    const compOpts = [`<option value="All">All Placement Exams</option>`]
      .concat(companies.map((c) => `<option value="${escapeHtml(c)}">${escapeHtml(c)}</option>`))
      .join("");
    $("global-company-select").innerHTML = compOpts;
    $("global-company-select").value = target_company || "All";
    $("quiz-company-select").innerHTML = compOpts;
    $("quiz-company-select").value = target_company || "All";

    // Quiz topic select
    const quizTopicOpts = [
      `<option value="Mixed">Mixed (All 16 Topics)</option>`,
      `<option value="Weak Topics">Weak Topics Drill</option>`,
      ...topics.map((t) => `<option value="${escapeHtml(t.name)}">${escapeHtml(t.name)}</option>`),
    ].join("");
    $("quiz-topic-select").innerHTML = quizTopicOpts;

    // Difficulty select
    $("quiz-difficulty-select").innerHTML = difficulties
      .map((d) => `<option value="${escapeHtml(d)}">${escapeHtml(d)}</option>`)
      .join("");
    $("quiz-difficulty-select").value = "Placement Exam Level";

    // Note selectors
    const noteHintOpts = [`<option value="">Auto-detect topic</option>`]
      .concat(topics.map((t) => `<option value="${escapeHtml(t.name)}">${escapeHtml(t.name)}</option>`))
      .join("");
    $("note-topic-hint").innerHTML = noteHintOpts;

    const filterOpts = [`<option value="All">All Topics</option>`]
      .concat(topics.map((t) => `<option value="${escapeHtml(t.name)}">${escapeHtml(t.name)}</option>`))
      .concat([`<option value="General Grammar">General Grammar</option>`])
      .join("");
    $("note-filter-category").innerHTML = filterOpts;
  }

  function updateModeIndicators() {
    const ai = state.meta?.ai_configured;
    const model = state.meta?.gemini_model || "gemini-3.5-flash-lite";
    const bankCount = state.meta?.offline_bank_count || 64;
    $("mode-dot").className = `status-dot ${ai ? "online" : "offline"}`;
    $("mode-pill-text").textContent = ai ? `Gemini AI · On` : `Offline · ${bankCount} MCQs`;
    $("bank-count-chip").textContent = `${bankCount} built-in MCQs`;

    const statusBox = $("modal-status-box");
    statusBox.className = `status-box ${ai ? "online" : "offline"}`;
    statusBox.innerHTML = ai
      ? `<strong>Connected:</strong> Using Google Gemini model <code>${escapeHtml(model)}</code> (with offline fallback if unreachable).`
      : `<strong>Offline Mode Active:</strong> No <code>GEMINI_API_KEY</code> detected. Full 16-topic lessons, ${bankCount} verified MCQs, SQLite tracking, and Markdown notes work locally.`;

    $("quiz-ai-toggle").checked = Boolean(ai);
    $("quiz-ai-toggle").disabled = !ai;
  }

  // --- Dashboard ---
  async function refreshDashboard() {
    try {
      const data = await api(`/api/dashboard?session_id=${encodeURIComponent(sessionId)}`);
      state.dashboard = data;
      const s = data.score_summary;

      $("kpi-score").textContent = `${s.correct} / ${s.attempted}`;
      $("kpi-incorrect").textContent = `${s.incorrect} mistake${s.incorrect === 1 ? "" : "s"} logged`;
      $("kpi-accuracy").textContent = `${s.accuracy}%`;
      $("kpi-streak").textContent = String(s.current_streak);
      $("kpi-best-streak").textContent = `Best streak: ${s.best_streak}`;
      $("kpi-notes").textContent = String(data.notes_count);

      updateScoreStrip(s);

      // Nav badges
      const weakCount = data.weak_topics.length;
      const weakBadge = $("weak-count-badge");
      weakBadge.textContent = String(weakCount);
      weakBadge.classList.toggle("hidden", weakCount === 0);

      const notesBadge = $("notes-count-badge");
      notesBadge.textContent = String(data.notes_count);
      notesBadge.classList.toggle("hidden", data.notes_count === 0);

      // Weak banner on Dashboard
      const banner = $("dash-weak-banner");
      if (weakCount > 0) {
        const names = data.weak_topics.slice(0, 3).map((w) => `${w.topic} (${w.accuracy}%)`).join(", ");
        $("dash-weak-title").textContent = `${weakCount} Weak Topic${weakCount === 1 ? "" : "s"} Need Extra Practice`;
        $("dash-weak-desc").textContent = `Repeated mistakes detected in: ${names}. Drill them to boost your placement exam score.`;
        banner.classList.remove("hidden");
      } else {
        banner.classList.add("hidden");
      }

      // Weak strip on Quiz tab
      const quizWeakStrip = $("quiz-weak-strip");
      if (weakCount > 0) {
        $("quiz-weak-strip-text").innerHTML = `<strong>Focus alert:</strong> ${weakCount} weak topic${weakCount === 1 ? "" : "s"} tracked (${escapeHtml(data.weak_topics.slice(0, 2).map((w) => w.topic).join(", "))}).`;
        quizWeakStrip.classList.remove("hidden");
      } else {
        quizWeakStrip.classList.add("hidden");
      }

      renderTopicMastery(data.topic_stats);
      renderRecentAttempts(data.recent_attempts);
    } catch (err) {
      toast(`Could not refresh dashboard: ${err.message}`, "error");
    }
  }

  function updateScoreStrip(s) {
    $("quiz-session-score").textContent = `${s.session_correct} / ${s.session_attempted}`;
    $("quiz-overall-score").textContent = `${s.correct} / ${s.attempted} (${s.accuracy}%)`;
    $("quiz-streak").textContent = String(s.current_streak);
  }

  function renderTopicMastery(stats) {
    const container = $("topic-mastery-list");
    container.innerHTML = stats
      .map((t) => {
        const barClass = t.attempted === 0 ? "" : t.accuracy >= 75 ? "good" : t.accuracy >= 50 ? "mid" : "low";
        const statusTag = t.is_weak ? " · Weak" : t.needs_review ? " · Review" : "";
        return `
          <div class="mastery-item ${t.is_weak ? "weak" : ""}" data-topic-practice="${escapeHtml(t.topic)}" title="Click to practice ${escapeHtml(t.topic)}">
            <div class="mastery-top">
              <span>${escapeHtml(t.topic)}</span>
              <span>${t.attempted > 0 ? `${t.accuracy}%` : "—"}</span>
            </div>
            <div class="mastery-bar">
              <div class="mastery-fill ${barClass}" style="width: ${t.attempted > 0 ? Math.max(4, t.accuracy) : 0}%"></div>
            </div>
            <div class="mastery-meta">${t.correct}/${t.attempted} correct${statusTag}</div>
          </div>
        `;
      })
      .join("");

    container.querySelectorAll("[data-topic-practice]").forEach((el) => {
      el.addEventListener("click", () => {
        startQuizFor(el.dataset.topicPractice, "Placement Exam Level");
      });
    });
  }

  function renderRecentAttempts(attempts) {
    const container = $("recent-attempts-list");
    if (!attempts.length) {
      container.innerHTML = `<p class="empty-state">No MCQs attempted yet. Start your first question to begin tracking progress and weak topics.</p>`;
      return;
    }
    container.innerHTML = attempts
      .map((a) => `
        <div class="recent-row">
          <div>
            <strong>${escapeHtml(a.topic)}</strong>
            <div class="mastery-meta">${escapeHtml(a.difficulty)} · ${escapeHtml(a.company_tag)} · Picked ${escapeHtml(a.selected_option)} (Ans: ${escapeHtml(a.correct_option)})</div>
          </div>
          <span class="recent-badge ${a.is_correct ? "ok" : "bad"}">${a.is_correct ? "Correct" : "Wrong"}</span>
        </div>
      `)
      .join("");
  }

  // --- Module A: Grammar Learning ---
  function renderTopicRail() {
    const container = $("learn-topic-list");
    const groups = {};
    for (const t of state.meta.topics) {
      if (!groups[t.category]) groups[t.category] = [];
      groups[t.category].push(t);
    }
    const html = Object.entries(groups)
      .map(([cat, items]) => {
        const buttons = items
          .map(
            (t) => `<button class="topic-rail-btn ${t.id === state.selectedTopicId ? "active" : ""}" data-topic-id="${escapeHtml(t.id)}" type="button">${escapeHtml(t.name)}</button>`
          )
          .join("");
        return `<div class="topic-cat-label">${escapeHtml(cat)}</div>${buttons}`;
      })
      .join("");
    container.innerHTML = html;

    container.querySelectorAll(".topic-rail-btn").forEach((btn) => {
      btn.addEventListener("click", () => {
        state.selectedTopicId = btn.dataset.topicId;
        renderTopicRail();
        loadLesson(state.selectedTopicId, false);
      });
    });
  }

  async function loadLesson(topicId, useAi) {
    const contentEl = $("lesson-content");
    const warningEl = $("lesson-warning");
    contentEl.innerHTML = `<div class="loading-state"><div class="spinner"></div><p>${useAi ? "Generating AI deep-dive lesson…" : "Loading lesson…"}</p></div>`;
    warningEl.classList.add("hidden");

    const company = $("global-company-select").value || "All";
    try {
      const lesson = await api(
        `/api/topics/${encodeURIComponent(topicId)}/lesson?company=${encodeURIComponent(company)}&use_ai=${useAi ? "true" : "false"}`
      );
      $("lesson-category-chip").textContent = lesson.category;
      $("lesson-source-chip").textContent = lesson.source === "gemini" ? "Gemini AI Lesson" : "Built-in Lesson";
      $("lesson-title").textContent = lesson.topic;

      if (lesson.warning) {
        warningEl.textContent = lesson.warning;
        warningEl.classList.remove("hidden");
      }

      const rulesHtml = lesson.rules.map((r) => `<li>${escapeHtml(r)}</li>`).join("");
      const examplesHtml = lesson.examples
        .map(
          (e) => `
          <div class="example-card">
            <div><strong>${escapeHtml(e.sentence)}</strong></div>
            <div class="example-note">${escapeHtml(e.note)}</div>
          </div>`
        )
        .join("");
      const mistakesHtml = lesson.common_mistakes
        .map(
          (m) => `
          <div class="mistake-card">
            <div class="mistake-wrong">&#10007; <strong>Wrong:</strong> ${escapeHtml(m.wrong)}</div>
            <div class="mistake-right">&#10003; <strong>Correct:</strong> ${escapeHtml(m.correct)}</div>
            <div class="mistake-reason">${escapeHtml(m.reason)}</div>
          </div>`
        )
        .join("");
      const shortcutsHtml = lesson.shortcuts.map((s) => `<li>${escapeHtml(s)}</li>`).join("");
      const tipsHtml = lesson.exam_tips.map((t) => `<li>${escapeHtml(t)}</li>`).join("");

      contentEl.innerHTML = `
        <p>${escapeHtml(lesson.simple_explanation)}</p>
        <div class="lesson-block"><h3>Grammatical Rules</h3><ul>${rulesHtml}</ul></div>
        <div class="lesson-block"><h3>Examples</h3>${examplesHtml}</div>
        <div class="lesson-block"><h3>Common Exam Mistakes</h3>${mistakesHtml}</div>
        <div class="lesson-block"><h3>Shortcuts &amp; Solving Techniques</h3><ul>${shortcutsHtml}</ul></div>
        <div class="lesson-block"><h3>Placement Exam Tips</h3><ul>${tipsHtml}</ul></div>
      `;
    } catch (err) {
      contentEl.innerHTML = `<p class="empty-state">Error loading lesson: ${escapeHtml(err.message)}</p>`;
    }
  }

  // --- Module B: Interactive MCQ Practice ---
  function startQuizFor(topic, difficulty = "Placement Exam Level") {
    switchTab("quiz");
    $("quiz-topic-select").value = topic;
    $("quiz-difficulty-select").value = difficulty;
    loadNextQuestion();
  }

  async function loadNextQuestion() {
    state.quiz.selectedOption = null;
    state.quiz.answered = false;
    state.quiz.currentQuestion = null;

    $("quiz-empty-state").classList.add("hidden");
    $("quiz-question-card").classList.add("hidden");
    $("quiz-loading-state").classList.remove("hidden");
    $("quiz-feedback").classList.add("hidden");

    const payload = {
      topic: $("quiz-topic-select").value || "Mixed",
      difficulty: $("quiz-difficulty-select").value || "Placement Exam Level",
      company: $("quiz-company-select").value || "All",
      session_id: sessionId,
      prefer_ai: Boolean($("quiz-ai-toggle").checked && state.meta?.ai_configured),
    };

    try {
      const q = await api("/api/quiz/next", {
        method: "POST",
        body: JSON.stringify(payload),
      });
      state.quiz.currentQuestion = q;
      renderActiveQuestion(q);
    } catch (err) {
      $("quiz-loading-state").classList.add("hidden");
      $("quiz-empty-state").classList.remove("hidden");
      toast(`Could not load question: ${err.message}`, "error");
    }
  }

  function renderActiveQuestion(q) {
    $("quiz-loading-state").classList.add("hidden");
    $("quiz-question-card").classList.remove("hidden");

    $("q-topic-chip").textContent = q.topic;
    $("q-difficulty-chip").textContent = q.difficulty;
    $("q-company-chip").textContent = `${q.company_tag} Style`;
    $("q-weak-chip").classList.toggle("hidden", !q.is_weak_topic_drill);
    $("q-source-chip").textContent = q.source === "gemini" ? "Gemini AI" : "Offline Bank";

    const warnEl = $("q-warning");
    if (q.warning) {
      warnEl.textContent = q.warning;
      warnEl.classList.remove("hidden");
    } else {
      warnEl.classList.add("hidden");
    }

    const passageBox = $("q-passage-box");
    if (q.passage) {
      $("q-passage-text").textContent = q.passage;
      passageBox.classList.remove("hidden");
    } else {
      passageBox.classList.add("hidden");
    }

    $("q-text").innerHTML = renderInlineMd(q.question);

    const grid = $("q-options-grid");
    grid.innerHTML = ["A", "B", "C", "D"]
      .map(
        (key) => `
        <button class="option-btn" type="button" data-option="${key}" role="radio" aria-checked="false">
          <span class="opt-key">${key}</span>
          <span>${escapeHtml(q.options[key] || "")}</span>
        </button>`
      )
      .join("");

    grid.querySelectorAll(".option-btn").forEach((btn) => {
      btn.addEventListener("click", () => selectOption(btn.dataset.option));
    });

    $("quiz-submit-btn").disabled = true;
    $("quiz-submit-btn").classList.remove("hidden");
    $("quiz-next-btn").classList.add("hidden");
    $("quiz-hint-text").textContent = "Select an option (A–D) to unlock Submit.";
  }

  function selectOption(letter) {
    if (state.quiz.answered || !state.quiz.currentQuestion) return;
    state.quiz.selectedOption = letter;
    document.querySelectorAll("#q-options-grid .option-btn").forEach((btn) => {
      const active = btn.dataset.option === letter;
      btn.classList.toggle("selected", active);
      btn.setAttribute("aria-checked", active ? "true" : "false");
    });
    $("quiz-submit-btn").disabled = false;
    $("quiz-hint-text").textContent = `Selected Option ${letter}. Press Enter or click Submit Answer.`;
  }

  async function submitAnswer() {
    const { currentQuestion, selectedOption, answered } = state.quiz;
    if (!currentQuestion || !selectedOption || answered) return;

    $("quiz-submit-btn").disabled = true;
    try {
      const result = await api("/api/quiz/answer", {
        method: "POST",
        body: JSON.stringify({
          instance_id: currentQuestion.instance_id,
          selected_option: selectedOption,
          session_id: sessionId,
        }),
      });
      state.quiz.answered = true;
      renderQuizFeedback(result);
      updateScoreStrip(result.score_summary);
      refreshDashboard();
    } catch (err) {
      $("quiz-submit-btn").disabled = false;
      toast(`Could not submit answer: ${err.message}`, "error");
    }
  }

  function renderQuizFeedback(res) {
    document.querySelectorAll("#q-options-grid .option-btn").forEach((btn) => {
      const opt = btn.dataset.option;
      btn.disabled = true;
      btn.classList.remove("selected");
      if (opt === res.correct_option) {
        btn.classList.add("correct");
      } else if (opt === res.selected_option && !res.is_correct) {
        btn.classList.add("wrong");
      }
    });

    $("quiz-submit-btn").classList.add("hidden");
    $("quiz-next-btn").classList.remove("hidden");
    $("quiz-hint-text").textContent = "Press Enter for the next question.";

    const banner = $("fb-banner");
    banner.className = `feedback-banner ${res.is_correct ? "ok" : "bad"}`;
    $("fb-verdict").textContent = res.is_correct
      ? `Correct! Option ${res.correct_option} is right.`
      : `Incorrect — you picked ${res.selected_option}, correct answer is ${res.correct_option}.`;
    $("fb-score-delta").textContent = `Session: ${res.score_summary.session_correct}/${res.score_summary.session_attempted}`;

    $("fb-explanation").textContent = res.explanation;

    $("fb-options-breakdown").innerHTML = res.option_feedback
      .map((item) => {
        const cls = item.is_correct ? "is-correct" : item.is_selected ? "is-wrong-pick" : "";
        const marker = item.is_correct ? "✓ Correct" : item.is_selected ? "✗ Your choice" : "Distractor";
        return `
          <div class="breakdown-item ${cls}">
            <strong>${escapeHtml(item.option)}) ${escapeHtml(item.text)}</strong>
            <span class="chip subtle" style="margin-left:6px">${marker}</span>
            <div style="margin-top:3px; color: var(--text-muted);">${escapeHtml(item.reason || "")}</div>
          </div>`;
      })
      .join("");

    $("fb-shortcut-text").textContent = res.shortcut_tip || "Review the explanation carefully and log tricky rules in Study Notes.";

    const st = res.topic_stat;
    let statusMsg = `${st.topic}: ${st.correct}/${st.attempted} correct (${st.accuracy}%).`;
    if (st.is_weak) {
      statusMsg += " ⚠ Flagged as a weak topic — extra practice recommended!";
    }
    $("fb-topic-status").textContent = statusMsg;

    $("quiz-feedback").classList.remove("hidden");
  }

  // --- Module C: Automatic Study Notes ---
  async function refreshNotes() {
    const search = $("note-search-input").value.trim();
    const category = $("note-filter-category").value || "All";
    const params = new URLSearchParams();
    if (search) params.set("search", search);
    if (category && category !== "All") params.set("category", category);

    try {
      const notes = await api(`/api/notes?${params.toString()}`);
      state.notes = notes;
      $("library-count-chip").textContent = `${notes.length} note${notes.length === 1 ? "" : "s"}`;
      renderNotesLibrary();
    } catch (err) {
      toast(`Failed to load notes: ${err.message}`, "error");
    }
  }

  function renderNotesLibrary() {
    const container = $("notes-library-list");
    if (!state.notes.length) {
      container.innerHTML = `<p class="empty-state">No notes found. Paste a grammar point above to generate structured 8-section notes.</p>`;
      return;
    }
    container.innerHTML = state.notes
      .map(
        (n) => `
        <button class="library-item ${state.selectedNote?.id === n.id ? "active" : ""}" data-note-id="${n.id}" type="button">
          <div class="library-item-title">${escapeHtml(n.topic_name)}</div>
          <div class="library-item-meta">
            <span>${escapeHtml(n.category_topic)}</span>
            <span>·</span>
            <span>${escapeHtml(n.source_mode)}</span>
          </div>
        </button>`
      )
      .join("");

    container.querySelectorAll("[data-note-id]").forEach((btn) => {
      btn.addEventListener("click", () => {
        const found = state.notes.find((x) => x.id === Number(btn.dataset.noteId));
        if (found) showNote(found);
      });
    });
  }

  async function generateNote(clarificationReply = null) {
    const rawText = clarificationReply ? state.pendingClarificationRaw : $("note-raw-input").value.trim();
    if (!rawText) {
      toast("Please paste a grammar rule, concept, or study points first.", "error");
      return;
    }
    const topicHint = $("note-topic-hint").value || null;
    const btn = clarificationReply ? $("note-clarify-submit-btn") : $("note-generate-btn");
    btn.disabled = true;
    const origText = btn.textContent;
    btn.textContent = "Generating…";
    $("note-warning").classList.add("hidden");

    try {
      const resp = await api("/api/notes/create", {
        method: "POST",
        body: JSON.stringify({
          raw_text: rawText,
          previous_raw_text: clarificationReply ? rawText : null,
          clarification_reply: clarificationReply,
          topic_hint: topicHint,
          prefer_ai: Boolean(state.meta?.ai_configured),
        }),
      });

      if (resp.warning) {
        $("note-warning").textContent = resp.warning;
        $("note-warning").classList.remove("hidden");
      }

      if (resp.status === "needs_clarification") {
        state.pendingClarificationRaw = rawText;
        $("note-clarification-questions").innerHTML = resp.clarification_questions
          .map((q) => `<li>${escapeHtml(q)}</li>`)
          .join("");
        $("note-clarification-input").value = "";
        $("note-clarification-box").classList.remove("hidden");
        toast("Please clarify the ambiguous point(s) first.");
      } else if (resp.note) {
        state.pendingClarificationRaw = null;
        $("note-clarification-box").classList.add("hidden");
        $("note-raw-input").value = "";
        await refreshNotes();
        showNote(resp.note);
        refreshDashboard();
        toast(`Saved note to ${resp.note.markdown_path}`, "success");
      }
    } catch (err) {
      toast(`Could not create note: ${err.message}`, "error");
    } finally {
      btn.disabled = false;
      btn.textContent = origText;
    }
  }

  function showNote(note) {
    state.selectedNote = note;
    renderNotesLibrary();
    $("note-viewer-empty").classList.add("hidden");
    $("note-viewer-content").classList.remove("hidden");
    $("nv-edit-form").classList.add("hidden");
    $("nv-rendered").classList.remove("hidden");

    $("nv-category").textContent = note.category_topic;
    $("nv-source").textContent = note.source_mode === "gemini" ? "Gemini AI" : note.source_mode === "manual" ? "Edited" : "Offline Formatter";
    $("nv-path").textContent = note.markdown_path;
    $("nv-title").textContent = note.topic_name;

    const d = note.structured_data;
    const listBlock = (title, items) => `
      <div class="note-section-block">
        <h3>${escapeHtml(title)}</h3>
        <ul>${(items || []).map((x) => `<li>${escapeHtml(x)}</li>`).join("") || "<li><em>None listed.</em></li>"}</ul>
      </div>`;

    const pqsHtml = (d.practice_questions || [])
      .map(
        (pq, idx) => `
        <div class="note-pq-card" data-pq-idx="${idx}">
          <div class="note-pq-q">Q${idx + 1}. ${escapeHtml(pq.question)}</div>
          <div class="note-pq-opts">
            ${["A", "B", "C", "D"]
              .map((letter) => {
                const txt = pq[`option_${letter.toLowerCase()}`] || "";
                return `<button class="note-pq-opt" type="button" data-letter="${letter}"><strong>${letter})</strong> ${escapeHtml(txt)}</button>`;
              })
              .join("")}
          </div>
          <div class="note-pq-exp hidden"></div>
        </div>`
      )
      .join("");

    $("nv-rendered").innerHTML = `
      <div class="note-section-block">
        <h3>1. Definition</h3>
        <p>${escapeHtml(d.definition)}</p>
      </div>
      ${listBlock("2. Important Rules", d.important_rules)}
      ${listBlock("3. Examples", d.examples)}
      ${listBlock("4. Important Exceptions", d.important_exceptions)}
      ${listBlock("5. Exam Shortcuts", d.exam_shortcuts)}
      ${listBlock("6. Common Mistakes", d.common_mistakes)}
      ${listBlock("7. Quick Revision", d.quick_revision)}
      <div class="note-section-block">
        <h3>8. Practice Questions (Attempt first — answers stay hidden!)</h3>
        ${pqsHtml || `<p class="muted-small">No practice questions attached yet.</p>`}
      </div>
    `;

    // Interactive spoiler-free practice questions inside the note!
    $("nv-rendered").querySelectorAll(".note-pq-card").forEach((card) => {
      const idx = Number(card.dataset.pqIdx);
      const pq = d.practice_questions[idx];
      const expEl = card.querySelector(".note-pq-exp");
      const btns = card.querySelectorAll(".note-pq-opt");
      btns.forEach((b) => {
        b.addEventListener("click", () => {
          const pick = b.dataset.letter;
          btns.forEach((other) => {
            other.disabled = true;
            if (other.dataset.letter === pq.correct_option) other.classList.add("correct");
            else if (other.dataset.letter === pick && pick !== pq.correct_option) other.classList.add("wrong");
          });
          expEl.innerHTML = `<strong>${pick === pq.correct_option ? "Correct!" : `Answer: ${escapeHtml(pq.correct_option)}.`}</strong> ${escapeHtml(pq.explanation)}`;
          expEl.classList.remove("hidden");
        });
      });
    });
  }

  function openEditNoteForm() {
    const n = state.selectedNote;
    if (!n) return;
    const d = n.structured_data;
    $("edit-topic-name").value = n.topic_name;
    $("edit-definition").value = d.definition || "";
    $("edit-rules").value = (d.important_rules || []).join("\n");
    $("edit-examples").value = (d.examples || []).join("\n");
    $("edit-exceptions").value = (d.important_exceptions || []).join("\n");
    $("edit-shortcuts").value = (d.exam_shortcuts || []).join("\n");
    $("edit-mistakes").value = (d.common_mistakes || []).join("\n");
    $("edit-revision").value = (d.quick_revision || []).join("\n");

    $("nv-rendered").classList.add("hidden");
    $("nv-edit-form").classList.remove("hidden");
  }

  async function saveEditedNote() {
    const n = state.selectedNote;
    if (!n) return;
    const splitLines = (id) => $(id).value.split("\n").map((s) => s.trim()).filter(Boolean);
    try {
      const updated = await api(`/api/notes/${n.id}`, {
        method: "PUT",
        body: JSON.stringify({
          topic_name: $("edit-topic-name").value.trim() || n.topic_name,
          category_topic: n.category_topic,
          definition: $("edit-definition").value.trim(),
          important_rules: splitLines("edit-rules"),
          examples: splitLines("edit-examples"),
          important_exceptions: splitLines("edit-exceptions"),
          exam_shortcuts: splitLines("edit-shortcuts"),
          common_mistakes: splitLines("edit-mistakes"),
          quick_revision: splitLines("edit-revision"),
          practice_questions: n.structured_data.practice_questions || [],
        }),
      });
      await refreshNotes();
      showNote(updated);
      toast("Note updated and .md file synced!", "success");
    } catch (err) {
      toast(`Failed to save edit: ${err.message}`, "error");
    }
  }

  async function deleteCurrentNote() {
    const n = state.selectedNote;
    if (!n) return;
    if (!confirm(`Delete "${n.topic_name}" and remove ${n.markdown_path}?`)) return;
    try {
      await api(`/api/notes/${n.id}`, { method: "DELETE" });
      state.selectedNote = null;
      $("note-viewer-content").classList.add("hidden");
      $("note-viewer-empty").classList.remove("hidden");
      await refreshNotes();
      refreshDashboard();
      toast("Note deleted.", "success");
    } catch (err) {
      toast(`Failed to delete note: ${err.message}`, "error");
    }
  }

  // --- Tutor Chat ---
  function appendChatBubble(role, text, suggestedAction = null) {
    const container = $("chat-messages");
    const div = document.createElement("div");
    div.className = `chat-bubble ${role}`;
    const actionHtml = suggestedAction
      ? `<div class="bubble-action"><button class="btn btn-sm btn-secondary" type="button" data-action-btn="1">${escapeHtml(suggestedAction.label)} &rarr;</button></div>`
      : "";
    div.innerHTML = `
      <div class="bubble-meta">${role === "user" ? "You" : "PrepPilot AI"}</div>
      <div class="bubble-body">${role === "user" ? escapeHtml(text) : renderSimpleMarkdown(text)}</div>
      ${actionHtml}
    `;
    if (suggestedAction) {
      div.querySelector("[data-action-btn]").addEventListener("click", () => {
        if (suggestedAction.tab === "quiz") {
          startQuizFor(suggestedAction.topic || "Mixed", suggestedAction.difficulty || "Placement Exam Level");
        } else if (suggestedAction.tab === "learn" && suggestedAction.topic) {
          const found = state.meta.topics.find((t) => t.name === suggestedAction.topic);
          switchTab("learn");
          if (found) {
            state.selectedTopicId = found.id;
            renderTopicRail();
            loadLesson(found.id, false);
          }
        } else if (suggestedAction.tab === "notes") {
          switchTab("notes");
          if (suggestedAction.prefill_text) $("note-raw-input").value = suggestedAction.prefill_text;
          if (suggestedAction.topic) $("note-topic-hint").value = suggestedAction.topic;
        } else {
          switchTab(suggestedAction.tab);
        }
      });
    }
    container.appendChild(div);
    container.scrollTop = container.scrollHeight;
  }

  async function sendChatMessage(rawMessage) {
    const message = rawMessage.trim();
    if (!message) return;
    appendChatBubble("user", message);
    state.chatHistory.push({ role: "user", content: message });
    $("chat-input").value = "";
    $("chat-send-btn").disabled = true;

    try {
      const resp = await api("/api/chat", {
        method: "POST",
        body: JSON.stringify({
          message,
          company: $("global-company-select").value || "All",
          history: state.chatHistory.slice(-10),
        }),
      });
      const reply = resp.warning ? `${resp.reply}\n\n*(${resp.warning})*` : resp.reply;
      appendChatBubble("assistant", reply, resp.suggested_action);
      state.chatHistory.push({ role: "assistant", content: resp.reply });
    } catch (err) {
      appendChatBubble("assistant", `Sorry, something went wrong: ${err.message}`);
    } finally {
      $("chat-send-btn").disabled = false;
    }
  }

  // --- Event Bindings ---
  function bindEvents() {
    document.querySelectorAll(".nav-item").forEach((btn) => {
      btn.addEventListener("click", () => switchTab(btn.dataset.tab));
    });

    $("theme-toggle-btn").addEventListener("click", toggleTheme);

    // Setup modal
    const openModal = () => $("setup-modal").classList.remove("hidden");
    const closeModal = () => $("setup-modal").classList.add("hidden");
    $("mode-pill-btn").addEventListener("click", openModal);
    $("settings-open-btn").addEventListener("click", openModal);
    $("setup-modal-close").addEventListener("click", closeModal);
    $("setup-modal").addEventListener("click", (e) => {
      if (e.target === $("setup-modal")) closeModal();
    });
    $("modal-test-ai-btn").addEventListener("click", async () => {
      const btn = $("modal-test-ai-btn");
      const out = $("modal-test-ai-result");
      btn.disabled = true;
      out.textContent = "Testing live connection…";
      out.style.color = "var(--text-muted)";
      try {
        const res = await api("/api/ai/test", { method: "POST" });
        out.textContent = res.message;
        out.style.color = res.ok ? "var(--success)" : "var(--danger)";
      } catch (err) {
        out.textContent = `Test failed: ${err.message}`;
        out.style.color = "var(--danger)";
      } finally {
        btn.disabled = false;
      }
    });

    // Target company preference
    $("global-company-select").addEventListener("change", async (e) => {
      const val = e.target.value;
      $("quiz-company-select").value = val;
      try {
        await api("/api/preferences", {
          method: "PUT",
          body: JSON.stringify({ target_company: val }),
        });
        toast(`Target exam set to ${val === "All" ? "All Placement Exams" : val}.`);
        if (state.activeTab === "learn" && state.selectedTopicId) {
          loadLesson(state.selectedTopicId, false);
        }
      } catch (_) {}
    });

    // Dashboard actions
    $("dash-start-quiz-btn").addEventListener("click", () => switchTab("quiz"));
    $("dash-go-quiz-link").addEventListener("click", () => switchTab("quiz"));
    $("dash-drill-weak-btn").addEventListener("click", () => startQuizFor("Weak Topics", "Placement Exam Level"));
    $("dash-reset-btn").addEventListener("click", async () => {
      if (!confirm("Reset all MCQ scores, streaks, and weak-topic history? Your saved notes will NOT be deleted.")) return;
      try {
        await api("/api/progress/reset", { method: "POST" });
        await refreshDashboard();
        toast("Quiz progress reset.", "success");
      } catch (err) {
        toast(`Reset failed: ${err.message}`, "error");
      }
    });

    // Learn actions
    $("learn-ai-btn").addEventListener("click", () => {
      if (state.selectedTopicId) loadLesson(state.selectedTopicId, true);
    });
    $("learn-practice-btn").addEventListener("click", () => {
      const found = state.meta.topics.find((t) => t.id === state.selectedTopicId);
      startQuizFor(found ? found.name : "Mixed", "Placement Exam Level");
    });

    // Quiz actions
    $("quiz-load-btn").addEventListener("click", loadNextQuestion);
    $("quiz-empty-start-btn").addEventListener("click", loadNextQuestion);
    $("quiz-switch-weak-btn").addEventListener("click", () => startQuizFor("Weak Topics", "Placement Exam Level"));
    $("quiz-submit-btn").addEventListener("click", submitAnswer);
    $("quiz-next-btn").addEventListener("click", loadNextQuestion);

    // Keyboard shortcuts on Quiz tab
    document.addEventListener("keydown", (e) => {
      if (state.activeTab !== "quiz") return;
      const tag = (e.target.tagName || "").toLowerCase();
      if (["input", "textarea", "select"].includes(tag)) return;

      const upper = e.key.toUpperCase();
      if (["A", "B", "C", "D"].includes(upper) && state.quiz.currentQuestion && !state.quiz.answered) {
        selectOption(upper);
      } else if (e.key === "Enter" && state.quiz.currentQuestion) {
        if (!state.quiz.answered && state.quiz.selectedOption) {
          e.preventDefault();
          submitAnswer();
        } else if (state.quiz.answered) {
          e.preventDefault();
          loadNextQuestion();
        }
      }
    });

    // Notes actions
    $("note-generate-btn").addEventListener("click", () => generateNote(null));
    $("note-clarify-submit-btn").addEventListener("click", () => {
      const reply = $("note-clarification-input").value.trim();
      if (!reply) {
        toast("Please write a short clarification first.", "error");
        return;
      }
      generateNote(reply);
    });
    $("note-clarify-cancel-btn").addEventListener("click", () => {
      state.pendingClarificationRaw = null;
      $("note-clarification-box").classList.add("hidden");
    });
    $("note-sample-btn").addEventListener("click", () => {
      $("note-topic-hint").value = "Subject-Verb Agreement";
      $("note-raw-input").value =
        "Neither nor and either or always match the verb with the closest subject. " +
        "Along with and as well as follow the first subject. " +
        "Exception: A number of takes plural verb, but the number of takes singular verb. " +
        "e.g. Neither the manager nor the developers were present.";
    });

    let searchTimer = null;
    $("note-search-input").addEventListener("input", () => {
      clearTimeout(searchTimer);
      searchTimer = setTimeout(refreshNotes, 200);
    });
    $("note-filter-category").addEventListener("change", refreshNotes);

    $("nv-edit-btn").addEventListener("click", openEditNoteForm);
    $("nv-cancel-edit-btn").addEventListener("click", () => {
      $("nv-edit-form").classList.add("hidden");
      $("nv-rendered").classList.remove("hidden");
    });
    $("nv-save-edit-btn").addEventListener("click", saveEditedNote);
    $("nv-delete-btn").addEventListener("click", deleteCurrentNote);
    $("nv-copy-md-btn").addEventListener("click", async () => {
      if (!state.selectedNote) return;
      try {
        await navigator.clipboard.writeText(state.selectedNote.markdown_content);
        toast("Markdown copied to clipboard!", "success");
      } catch (_) {
        toast("Could not access clipboard.", "error");
      }
    });
    $("nv-download-btn").addEventListener("click", () => {
      if (!state.selectedNote) return;
      window.location.href = `/api/notes/${state.selectedNote.id}/download`;
    });

    // Chat actions
    $("chat-form").addEventListener("submit", (e) => {
      e.preventDefault();
      sendChatMessage($("chat-input").value);
    });
    $("tutor-clear-btn").addEventListener("click", () => {
      state.chatHistory = [];
      $("chat-messages").innerHTML = `
        <div class="chat-bubble assistant">
          <div class="bubble-meta">PrepPilot AI</div>
          <div class="bubble-body">Chat cleared! What would you like to study next?</div>
        </div>`;
    });
    document.querySelectorAll("[data-prompt]").forEach((chip) => {
      chip.addEventListener("click", () => sendChatMessage(chip.dataset.prompt));
    });
  }

  document.addEventListener("DOMContentLoaded", init);
})();
