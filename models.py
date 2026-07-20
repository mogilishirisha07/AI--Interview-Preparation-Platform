"""
models.py
---------
SQLAlchemy ORM models. These map directly onto the schema described
in the project spec (users, questions, interview_sessions, answers,
coding_questions) plus a couple of supporting tables
(coding_submissions, notifications) needed to make those modules work.
"""

from datetime import datetime
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash
from extensions import db


class User(UserMixin, db.Model):
    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), nullable=False)
    email = db.Column(db.String(150), unique=True, nullable=False, index=True)
    password = db.Column(db.String(255), nullable=False)  # hashed
    role = db.Column(db.String(20), nullable=False, default="student")  # student | admin
    college = db.Column(db.String(150))
    branch = db.Column(db.String(100))
    target_role = db.Column(db.String(100))  # e.g. "SDE", "Data Analyst"
    dark_mode = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    sessions = db.relationship("InterviewSession", backref="user", lazy=True, cascade="all, delete-orphan")
    submissions = db.relationship("CodingSubmission", backref="user", lazy=True, cascade="all, delete-orphan")
    notifications = db.relationship("Notification", backref="user", lazy=True, cascade="all, delete-orphan")

    def set_password(self, raw_password):
        self.password = generate_password_hash(raw_password)

    def check_password(self, raw_password):
        return check_password_hash(self.password, raw_password)

    def is_admin(self):
        return self.role == "admin"


class Question(db.Model):
    __tablename__ = "questions"

    id = db.Column(db.Integer, primary_key=True)
    category = db.Column(db.String(50), nullable=False)   # HR | Technical | Aptitude
    topic = db.Column(db.String(100))                      # e.g. DBMS, OOP, Arrays
    difficulty = db.Column(db.String(20), nullable=False)  # Easy | Medium | Hard
    question = db.Column(db.Text, nullable=False)
    ideal_keywords = db.Column(db.Text)  # comma-separated keywords used for AI relevance scoring

    answers = db.relationship("Answer", backref="question", lazy=True)


class InterviewSession(db.Model):
    __tablename__ = "interview_sessions"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    category = db.Column(db.String(50), nullable=False)
    difficulty = db.Column(db.String(20), nullable=False)
    mode = db.Column(db.String(20), default="practice")  # practice | mock
    date = db.Column(db.DateTime, default=datetime.utcnow)
    score = db.Column(db.Float, default=0.0)
    duration = db.Column(db.Integer, default=0)  # seconds
    status = db.Column(db.String(20), default="in_progress")  # in_progress | completed

    answers = db.relationship("Answer", backref="session", lazy=True, cascade="all, delete-orphan")


class Answer(db.Model):
    __tablename__ = "answers"

    id = db.Column(db.Integer, primary_key=True)
    session_id = db.Column(db.Integer, db.ForeignKey("interview_sessions.id"), nullable=False)
    question_id = db.Column(db.Integer, db.ForeignKey("questions.id"), nullable=False)
    answer = db.Column(db.Text)
    ai_feedback = db.Column(db.Text)
    grammar_score = db.Column(db.Float, default=0.0)
    relevance_score = db.Column(db.Float, default=0.0)
    technical_score = db.Column(db.Float, default=0.0)
    confidence_score = db.Column(db.Float, default=0.0)
    score = db.Column(db.Float, default=0.0)  # overall (0-100)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)


class CodingQuestion(db.Model):
    __tablename__ = "coding_questions"

    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(150), nullable=False)
    description = db.Column(db.Text, nullable=False)
    sample_input = db.Column(db.Text)
    sample_output = db.Column(db.Text)
    difficulty = db.Column(db.String(20), nullable=False)  # Easy | Medium | Hard
    starter_code = db.Column(db.Text)

    submissions = db.relationship("CodingSubmission", backref="coding_question", lazy=True)


class CodingSubmission(db.Model):
    __tablename__ = "coding_submissions"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    coding_question_id = db.Column(db.Integer, db.ForeignKey("coding_questions.id"), nullable=False)
    code = db.Column(db.Text)
    output = db.Column(db.Text)
    passed = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)


class Notification(db.Model):
    __tablename__ = "notifications"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    message = db.Column(db.String(255), nullable=False)
    is_read = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
