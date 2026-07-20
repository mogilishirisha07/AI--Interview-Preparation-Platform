"""
routes/admin.py
----------------
Module 8: Admin Module — manage users, manage interview categories
(questions), view student reports, view analytics.
All routes are protected by the admin_required decorator.
"""

from functools import wraps
from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required, current_user

from extensions import db
from models import User, Question, InterviewSession, CodingQuestion

admin_bp = Blueprint("admin", __name__, url_prefix="/admin")


def admin_required(f):
    @wraps(f)
    def wrapper(*args, **kwargs):
        if not current_user.is_authenticated or not current_user.is_admin():
            flash("Admin access required.", "danger")
            return redirect(url_for("dashboard.index"))
        return f(*args, **kwargs)
    return wrapper


@admin_bp.route("/")
@login_required
@admin_required
def index():
    total_users = User.query.filter_by(role="student").count()
    total_sessions = InterviewSession.query.filter_by(status="completed").count()
    total_questions = Question.query.count()
    total_coding_questions = CodingQuestion.query.count()

    avg_scores = db.session.query(db.func.avg(InterviewSession.score)).filter(
        InterviewSession.status == "completed"
    ).scalar()
    avg_score = round(avg_scores, 1) if avg_scores else 0

    category_breakdown = db.session.query(
        InterviewSession.category, db.func.count(InterviewSession.id)
    ).filter(InterviewSession.status == "completed").group_by(InterviewSession.category).all()

    return render_template(
        "admin/index.html",
        total_users=total_users, total_sessions=total_sessions,
        total_questions=total_questions, total_coding_questions=total_coding_questions,
        avg_score=avg_score, category_breakdown=category_breakdown,
    )


# ---------------------------------------------------------------- USERS ----
@admin_bp.route("/users")
@login_required
@admin_required
def users():
    all_users = User.query.order_by(User.created_at.desc()).all()
    return render_template("admin/users.html", users=all_users)


@admin_bp.route("/users/<int:user_id>/toggle-role", methods=["POST"])
@login_required
@admin_required
def toggle_role(user_id):
    user = User.query.get_or_404(user_id)
    if user.id == current_user.id:
        flash("You cannot change your own role.", "warning")
        return redirect(url_for("admin.users"))
    user.role = "admin" if user.role == "student" else "student"
    db.session.commit()
    flash(f"{user.name}'s role updated to {user.role}.", "success")
    return redirect(url_for("admin.users"))


@admin_bp.route("/users/<int:user_id>/delete", methods=["POST"])
@login_required
@admin_required
def delete_user(user_id):
    user = User.query.get_or_404(user_id)
    if user.id == current_user.id:
        flash("You cannot delete your own account.", "warning")
        return redirect(url_for("admin.users"))
    db.session.delete(user)
    db.session.commit()
    flash("User deleted.", "info")
    return redirect(url_for("admin.users"))


# ----------------------------------------------------------- QUESTIONS ----
@admin_bp.route("/questions", methods=["GET", "POST"])
@login_required
@admin_required
def questions():
    if request.method == "POST":
        q = Question(
            category=request.form.get("category"),
            topic=request.form.get("topic"),
            difficulty=request.form.get("difficulty"),
            question=request.form.get("question"),
            ideal_keywords=request.form.get("ideal_keywords"),
        )
        db.session.add(q)
        db.session.commit()
        flash("Question added.", "success")
        return redirect(url_for("admin.questions"))

    all_questions = Question.query.order_by(Question.id.desc()).all()
    return render_template("admin/questions.html", questions=all_questions)


@admin_bp.route("/questions/<int:question_id>/delete", methods=["POST"])
@login_required
@admin_required
def delete_question(question_id):
    q = Question.query.get_or_404(question_id)
    db.session.delete(q)
    db.session.commit()
    flash("Question deleted.", "info")
    return redirect(url_for("admin.questions"))


# ------------------------------------------------------ CODING QUESTIONS --
@admin_bp.route("/coding-questions", methods=["GET", "POST"])
@login_required
@admin_required
def coding_questions():
    if request.method == "POST":
        cq = CodingQuestion(
            title=request.form.get("title"),
            description=request.form.get("description"),
            sample_input=request.form.get("sample_input"),
            sample_output=request.form.get("sample_output"),
            difficulty=request.form.get("difficulty"),
            starter_code=request.form.get("starter_code"),
        )
        db.session.add(cq)
        db.session.commit()
        flash("Coding question added.", "success")
        return redirect(url_for("admin.coding_questions"))

    all_cq = CodingQuestion.query.order_by(CodingQuestion.id.desc()).all()
    return render_template("admin/coding_questions.html", coding_questions=all_cq)


@admin_bp.route("/coding-questions/<int:cq_id>/delete", methods=["POST"])
@login_required
@admin_required
def delete_coding_question(cq_id):
    cq = CodingQuestion.query.get_or_404(cq_id)
    db.session.delete(cq)
    db.session.commit()
    flash("Coding question deleted.", "info")
    return redirect(url_for("admin.coding_questions"))


# ---------------------------------------------------------------- REPORTS --
@admin_bp.route("/reports")
@login_required
@admin_required
def reports():
    students = User.query.filter_by(role="student").all()
    report_rows = []
    for s in students:
        sessions = InterviewSession.query.filter_by(user_id=s.id, status="completed").all()
        scores = [sess.score for sess in sessions if sess.score is not None]
        report_rows.append({
            "user": s,
            "session_count": len(sessions),
            "avg_score": round(sum(scores) / len(scores), 1) if scores else 0,
        })
    return render_template("admin/reports.html", report_rows=report_rows)
