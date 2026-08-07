"""
routes/dashboard.py
--------------------
Student dashboard: stats cards, weak/strong topics, progress charts.
"""

from flask import Blueprint, render_template, jsonify
from flask_login import login_required, current_user

from models import InterviewSession, Answer, Question, Notification
import ai_engine

dashboard_bp = Blueprint("dashboard", __name__)


def _answers_with_questions(user_id):
    rows = (
        Answer.query.join(InterviewSession, Answer.session_id == InterviewSession.id)
        .join(Question, Answer.question_id == Question.id)
        .filter(InterviewSession.user_id == user_id)
        .with_entities(Answer, Question)
        .all()
    )
    return rows


@dashboard_bp.route("/dashboard")
@login_required
def index():
    sessions = InterviewSession.query.filter_by(user_id=current_user.id, status="completed").order_by(
        InterviewSession.date.desc()
    ).all()

    total_sessions = len(sessions)
    scores = [s.score for s in sessions if s.score is not None]
    avg_score = round(sum(scores) / len(scores), 1) if scores else 0
    highest = round(max(scores), 1) if scores else 0
    lowest = round(min(scores), 1) if scores else 0

    qa_rows = _answers_with_questions(current_user.id)
    weak_topics = ai_engine.detect_weak_topics(qa_rows)
    strong_topics = ai_engine.detect_strong_topics(qa_rows)
    predicted_score = ai_engine.predict_interview_score(scores[:10])

    notifications = Notification.query.filter_by(user_id=current_user.id, is_read=False).order_by(
        Notification.created_at.desc()
    ).limit(5).all()
    for s in sessions:
        print(f"ID={s.id}, Category={s.category}, Difficulty={s.difficulty}")

    return render_template(
        "dashboard/index.html",
        total_sessions=total_sessions,
        avg_score=avg_score,
        highest=highest,
        lowest=lowest,
        weak_topics=weak_topics,
        strong_topics=strong_topics,
        predicted_score=predicted_score,
        recent_sessions=sessions[:5],
        notifications=notifications,
    )


@dashboard_bp.route("/api/progress-data")
@login_required
def progress_data():
    """JSON feed consumed by Chart.js on the dashboard."""
    sessions = InterviewSession.query.filter_by(
        user_id=current_user.id, status="completed"
    ).order_by(InterviewSession.date.asc()).all()

    weekly = {}
    for s in sessions:
        week_label = s.date.strftime("Wk %U")
        weekly.setdefault(week_label, []).append(s.score)
    weekly_labels = list(weekly.keys())[-8:]
    weekly_values = [round(sum(weekly[w]) / len(weekly[w]), 1) for w in weekly_labels]

    monthly = {}
    for s in sessions:
        month_label = s.date.strftime("%b %Y")
        monthly.setdefault(month_label, []).append(s.score)
    monthly_labels = list(monthly.keys())[-6:]
    monthly_values = [round(sum(monthly[m]) / len(monthly[m]), 1) for m in monthly_labels]

    qa_rows = _answers_with_questions(current_user.id)
    topic_scores = {}
    for ans, q in qa_rows:
        key = q.topic or q.category
        topic_scores.setdefault(key, []).append(ans.score or 0)
    topic_labels = list(topic_scores.keys())
    topic_values = [round(sum(v) / len(v), 1) for v in topic_scores.values()]

    category_counts = {}
    for s in sessions:
        category_counts[s.category] = category_counts.get(s.category, 0) + 1

    return jsonify({
        "weekly": {"labels": weekly_labels, "values": weekly_values},
        "monthly": {"labels": monthly_labels, "values": monthly_values},
        "topics": {"labels": topic_labels, "values": topic_values},
        "categories": {"labels": list(category_counts.keys()), "values": list(category_counts.values())},
        "score_trend": {
            "labels": [s.date.strftime("%d %b") for s in sessions[-15:]],
            "values": [s.score for s in sessions[-15:]],
        },
    })
