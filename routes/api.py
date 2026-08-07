"""
routes/api.py
--------------
Small supporting JSON endpoints: Search Questions, Notifications.
"""

from flask import Blueprint, request, jsonify
from flask_login import login_required, current_user

from extensions import db
from models import Question, Notification

api_bp = Blueprint("api", __name__, url_prefix="/api")


@api_bp.route("/questions/search")
@login_required
def search_questions():
    term = request.args.get("q", "").strip()
    category = request.args.get("category", "")
    difficulty = request.args.get("difficulty", "")

    query = Question.query
    if term:
        query = query.filter(Question.question.ilike(f"%{term}%"))
    if category:
        query = query.filter_by(category=category)
    if difficulty:
        query = query.filter_by(difficulty=difficulty)

    results = query.limit(50).all()
    return jsonify([
        {"id": q.id, "category": q.category, "topic": q.topic, "difficulty": q.difficulty, "question": q.question}
        for q in results
    ])


@api_bp.route("/notifications/mark-read/<int:notification_id>", methods=["POST"])
@login_required
def mark_notification_read(notification_id):
    note = Notification.query.get_or_404(notification_id)
    if note.user_id != current_user.id:
        return jsonify({"error": "unauthorized"}), 403
    note.is_read = True
    db.session.commit()
    return jsonify({"status": "ok"})
