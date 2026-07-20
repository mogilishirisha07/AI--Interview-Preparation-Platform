# 🎓 AI Interview Preparation Platform

A full-stack web application built for a 3rd-year Computer Science Engineering IPD project.
It helps students prepare for **HR, Technical, and Aptitude interviews** using an AI-style
question generator, an automated answer evaluator, a coding practice module, timed mock
interviews, and a full analytics dashboard.

---

## ✨ Features

| Module | What it does |
|---|---|
| **Authentication** | Register, login, forgot password, profile management (Flask-Login + hashed passwords) |
| **Dashboard** | Practice count, average/highest/lowest score, weak/strong topics, predicted next score, recent sessions |
| **AI Interview Generator** | Pick HR / Technical / Aptitude + Easy / Medium / Hard → get a randomized set of questions every session |
| **Answer Evaluation** | Scores every answer on **Grammar, Relevance, Technical Accuracy, Confidence** + written feedback |
| **Coding Practice** | Online Python editor, "Run Code", output vs expected-output comparison, search & filter by difficulty |
| **Mock Interview** | Timer-based, one question at a time, auto-submits when time runs out, final performance report |
| **Progress Tracking** | Weekly / monthly progress charts, topic-wise radar chart, score trend line (Chart.js) |
| **Admin Module** | Manage users (promote/demote/delete), manage question bank, manage coding problems, view per-student reports & analytics |
| **Resume-Based Questions** | Paste resume text → get tailored technical questions |
| **PDF Export** | Download a full interview performance report as PDF (ReportLab) |
| **Email Score Report** | Endpoint ready to email reports (simulated by default — see Configuration) |
| **Dark Mode** | Per-user toggle, persisted in DB |
| **Responsive Design** | Bootstrap 5, mobile-friendly |
| **Search Questions** | `/api/questions/search` + filters on the Coding Practice page |

---

## 🧱 Tech Stack

- **Frontend:** HTML5, CSS3, Bootstrap 5, vanilla JavaScript, Chart.js
- **Backend:** Python 3, Flask (application-factory + blueprints)
- **Database:** SQLite (via Flask-SQLAlchemy ORM)
- **Auth:** Flask-Login with Werkzeug password hashing
- **AI Layer:** Local rule-based engine (`ai_engine.py`) — **works with zero API keys**,
  but is written so it can be swapped for OpenAI / Hugging Face with no changes to routes or templates
- **PDF:** ReportLab
- **Code Execution:** Python `subprocess` sandbox with timeout, for the Coding Practice module

---

## 📁 Project Structure

```
ai-interview-platform/
├── app.py                     # Flask app factory + entry point
├── config.py                  # Central configuration (env-driven)
├── extensions.py              # db, login_manager singletons
├── models.py                  # SQLAlchemy models (users, questions, sessions, answers, coding_*, notifications)
├── ai_engine.py                # AI question selection, answer evaluation, feedback, weak/strong topic detection
├── seed_data.py                # Demo data: 2 accounts, 45 interview Qs, 8 coding problems, sample history
├── requirements.txt
├── database/
│   ├── schema.sql              # Reference SQL schema (mirrors models.py)
│   └── seed.sql                # Reference sample INSERTs
├── routes/
│   ├── auth.py                 # register / login / logout / forgot-password / profile / dark mode
│   ├── dashboard.py             # dashboard page + /api/progress-data (Chart.js feed)
│   ├── interview.py             # AI interview generator, session flow, answer eval, mock mode, resume-based, PDF, email
│   ├── coding.py                 # coding problem list, editor, run-code endpoint
│   ├── admin.py                  # admin dashboard, user/question/coding-question management, reports
│   └── api.py                    # question search, notifications
├── utils/
│   ├── code_runner.py            # sandboxed subprocess Python executor
│   └── report_generator.py       # PDF report builder (ReportLab)
├── static/
│   ├── css/style.css
│   └── js/main.js
└── templates/                    # Jinja2 templates (auth/, dashboard/, interview/, coding/, admin/, errors/)
```

---

## 🚀 Setup Instructions (VS Code / Local Machine)

### 1. Prerequisites
- Python 3.10+ installed
- (Recommended) [Visual Studio Code](https://code.visualstudio.com/) with the Python extension

### 2. Get the project & create a virtual environment
```bash
cd ai-interview-platform

python -m venv venv

# Activate it:
# Windows:
venv\Scripts\activate
# macOS/Linux:
source venv/bin/activate
```

### 3. Install dependencies
```bash
pip install -r requirements.txt
```

### 4. Run the app
```bash
python app.py
```
On the **very first run**, the app will:
1. Create `instance/interview_platform.db` (SQLite)
2. Auto-seed it with demo data

You'll see in the terminal:
```
Database seeded with demo data:
  Admin   -> admin@example.com / admin123
  Student -> student@example.com / student123
```

### 5. Open the app
Go to **http://127.0.0.1:5000** in your browser.

- Log in as **student** to use the interview/coding/dashboard features.
- Log in as **admin** to manage users, questions, and view reports.

### 6. Resetting the database
Delete `instance/interview_platform.db` and restart `python app.py` — it will be recreated and reseeded automatically.

---

## ⚙️ Configuration (optional)

All configuration is environment-driven (see `config.py`). Nothing needs to be set to run the
demo — sensible defaults are used. To customize, create a `.env` file or set environment
variables:

| Variable | Purpose | Default |
|---|---|---|
| `SECRET_KEY` | Flask session secret | dev key (change in production) |
| `DATABASE_URL` | SQLAlchemy DB URI | local SQLite file |
| `AI_PROVIDER` | `local` or `openai` | `local` |
| `OPENAI_API_KEY` | Needed only if `AI_PROVIDER=openai` | empty |
| `MAIL_ENABLED` | `true` to actually send emails | `false` (email feature responds with a simulated message) |
| `MAIL_SERVER`, `MAIL_PORT`, `MAIL_USERNAME`, `MAIL_PASSWORD` | SMTP creds if `MAIL_ENABLED=true` | — |

### Plugging in a real LLM (OpenAI / Hugging Face)
`ai_engine.py` is intentionally isolated from the rest of the app. Every function
(`pick_questions`, `evaluate_answer`, `generate_feedback`, `generate_resume_questions`, etc.)
has a docstring showing exactly what prompt/response shape to use if you want to replace the
local heuristic logic with a real LLM call — the routes and templates never need to change.

---

## 🧠 How the "AI" Works (Local Mode)

No API key is required to demo this project. The built-in AI engine:

- **Question generation** — randomly samples from a categorized/tagged question bank (45 interview Qs + 8 coding problems included), so every session is different.
- **Answer evaluation** — scores Grammar (sentence structure heuristics), Relevance (keyword
  overlap against the question + curated "ideal keywords"), Technical Accuracy (keyword density +
  specificity), and Confidence (length, filler words, hedging language) — each 0-100, combined into
  a weighted overall score.
- **Feedback generation** — turns those 4 scores into a human-readable verdict + targeted tips.
- **Weak/strong topic detection & difficulty recommendation** — aggregates per-topic average
  scores across all of a student's sessions.
- **Score prediction** — a simple recency-weighted average of recent session scores.

This keeps the project **fully functional and gradeable without any paid API**, while being
architected so a real GPT-based backend is a drop-in upgrade.

---

## 🔒 Coding Sandbox Notes

The Coding Practice "Run Code" feature executes submitted Python in a separate `subprocess`
(not `exec()` in-process) with a **5-second timeout**, so a crash or infinite loop can't take
down the Flask server. This is appropriate for a local, single-user academic project. If you
ever deploy this publicly, additionally sandbox execution inside a container (no network,
read-only filesystem, CPU/memory limits) before accepting arbitrary code from untrusted users.

---

## 📊 Database Schema (SQLite)

- `users` — id, name, email, password (hashed), role, college, branch, target_role, dark_mode
- `questions` — id, category, topic, difficulty, question, ideal_keywords
- `interview_sessions` — id, user_id, category, difficulty, mode, date, score, duration, status
- `answers` — id, session_id, question_id, answer, ai_feedback, grammar/relevance/technical/confidence_score, score
- `coding_questions` — id, title, description, sample_input, sample_output, difficulty, starter_code
- `coding_submissions` — id, user_id, coding_question_id, code, output, passed
- `notifications` — id, user_id, message, is_read

See `database/schema.sql` for the full reference DDL.

---

## ✅ Tested Flows

The following were manually verified end-to-end during development:
register → login → dashboard → start interview (practice & mock modes) → answer each
question → AI scoring/feedback → session finish/report → PDF export → email-report
(simulated) → coding problem list/search/filter → online editor → run code (pass, fail, and
runtime-error cases) → admin login → manage users/questions/coding-questions → student
reports → dark mode toggle → forgot password → resume-based question generation → question
search API.

---

## 📌 Notes for Viva / Demo

- Demo accounts are seeded automatically — no manual DB setup required.
- The AI is rule-based by design (no external cost/dependency) but documented for LLM upgrade.
- All 8 required modules from the spec are implemented and wired together.
- Charts (weekly, monthly, topic radar, score trend, category doughnut) are powered by
  live JSON endpoints, not hardcoded data.
