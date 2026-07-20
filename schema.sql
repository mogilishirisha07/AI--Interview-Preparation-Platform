-- =============================================================
-- AI Interview Preparation Platform — SQLite Schema
-- =============================================================
-- NOTE: The Flask app creates these tables automatically via
-- SQLAlchemy (db.create_all()) on first run. This file is provided
-- as a reference / for manual inspection and matches models.py.
-- =============================================================

PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name VARCHAR(120) NOT NULL,
    email VARCHAR(150) NOT NULL UNIQUE,
    password VARCHAR(255) NOT NULL,
    role VARCHAR(20) NOT NULL DEFAULT 'student',   -- student | admin
    college VARCHAR(150),
    branch VARCHAR(100),
    target_role VARCHAR(100),
    dark_mode BOOLEAN DEFAULT 0,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS questions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    category VARCHAR(50) NOT NULL,      -- HR | Technical | Aptitude
    topic VARCHAR(100),
    difficulty VARCHAR(20) NOT NULL,    -- Easy | Medium | Hard
    question TEXT NOT NULL,
    ideal_keywords TEXT                 -- comma-separated keywords for AI relevance scoring
);

CREATE TABLE IF NOT EXISTS interview_sessions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    category VARCHAR(50) NOT NULL,
    difficulty VARCHAR(20) NOT NULL,
    mode VARCHAR(20) DEFAULT 'practice',   -- practice | mock
    date DATETIME DEFAULT CURRENT_TIMESTAMP,
    score FLOAT DEFAULT 0,
    duration INTEGER DEFAULT 0,            -- seconds
    status VARCHAR(20) DEFAULT 'in_progress'
);

CREATE TABLE IF NOT EXISTS answers (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    session_id INTEGER NOT NULL REFERENCES interview_sessions(id) ON DELETE CASCADE,
    question_id INTEGER NOT NULL REFERENCES questions(id),
    answer TEXT,
    ai_feedback TEXT,
    grammar_score FLOAT DEFAULT 0,
    relevance_score FLOAT DEFAULT 0,
    technical_score FLOAT DEFAULT 0,
    confidence_score FLOAT DEFAULT 0,
    score FLOAT DEFAULT 0,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS coding_questions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    title VARCHAR(150) NOT NULL,
    description TEXT NOT NULL,
    sample_input TEXT,
    sample_output TEXT,
    difficulty VARCHAR(20) NOT NULL,
    starter_code TEXT
);

CREATE TABLE IF NOT EXISTS coding_submissions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    coding_question_id INTEGER NOT NULL REFERENCES coding_questions(id),
    code TEXT,
    output TEXT,
    passed BOOLEAN DEFAULT 0,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS notifications (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    message VARCHAR(255) NOT NULL,
    is_read BOOLEAN DEFAULT 0,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX IF NOT EXISTS idx_answers_session ON answers(session_id);
CREATE INDEX IF NOT EXISTS idx_sessions_user ON interview_sessions(user_id);
CREATE INDEX IF NOT EXISTS idx_questions_category_difficulty ON questions(category, difficulty);
