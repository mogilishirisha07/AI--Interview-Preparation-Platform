"""
config.py
---------
Central configuration for the AI Interview Preparation Platform.

All environment-driven settings live here. To use a real AI provider
(OpenAI or Hugging Face) instead of the built-in rule-based AI engine,
set the corresponding environment variables and flip AI_PROVIDER.
"""

import os

BASE_DIR = os.path.abspath(os.path.dirname(__file__))


class Config:
    # --- Core Flask settings ---
    SECRET_KEY = os.environ.get("SECRET_KEY", "dev-secret-key-change-in-production")

    # --- Database (SQLite) ---
    SQLALCHEMY_DATABASE_URI = os.environ.get(
        "DATABASE_URL", f"sqlite:///{os.path.join(BASE_DIR, 'instance', 'interview_platform.db')}"
    )
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    # --- AI Integration ---
    # "local"  -> built-in rule-based AI engine (works out of the box, no API key needed)
    # "openai" -> uses OpenAI API (requires OPENAI_API_KEY)
    AI_PROVIDER = os.environ.get("AI_PROVIDER", "local")
    OPENAI_API_KEY = os.environ.get("OPENAI_API_KEY", "")
    OPENAI_MODEL = os.environ.get("OPENAI_MODEL", "gpt-4o-mini")

    # --- Mail (for "Email Score Report" feature) ---
    MAIL_ENABLED = os.environ.get("MAIL_ENABLED", "false").lower() == "true"
    MAIL_SERVER = os.environ.get("MAIL_SERVER", "smtp.gmail.com")
    MAIL_PORT = int(os.environ.get("MAIL_PORT", 587))
    MAIL_USERNAME = os.environ.get("MAIL_USERNAME", "")
    MAIL_PASSWORD = os.environ.get("MAIL_PASSWORD", "")

    # --- Coding sandbox ---
    CODE_EXEC_TIMEOUT_SECONDS = 5

    # --- Pagination / misc ---
    QUESTIONS_PER_SESSION = 5
