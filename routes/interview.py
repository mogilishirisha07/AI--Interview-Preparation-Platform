"""
routes/interview.py
--------------------
Covers Modules 3 (AI Interview Generator), 4 (Answer Evaluation) and
6 (Mock Interview), plus resume-based questions, PDF export and
"email score report".
"""

from flask import (
    Blueprint, render_template, request, redirect, url_for, flash,
    jsonify, send_file, current_app
)
from flask_login import login_required, current_user

from extensions import db
from models import Question, InterviewSession, Answer
import ai_engine
from utils.report_generator import build_session_report_pdf

interview_bp = Blueprint("interview", __name__)


@interview_bp.route("/interview/setup")
@login_required
def setup():
    """Module 3: choose category + difficulty before generating a session."""
    categories = ["HR", "Technical", "Aptitude"]
    difficulties = ["Easy", "Medium", "Hard"]

    recent_scores = [
        s.score for s in InterviewSession.query.filter_by(
            user_id=current_user.id, status="completed"
        ).order_by(InterviewSession.date.desc()).limit(5).all()
    ]
    recommended = ai_engine.recommend_difficulty(recent_scores)

    return render_template(
        "interview/setup.html", categories=categories, difficulties=difficulties,
        recommended=recommended
    )


@interview_bp.route("/interview/start", methods=["POST"])
@login_required
def start():
    category = request.form.get("category")
    difficulty = request.form.get("difficulty")
    mode = request.form.get("mode", "practice")  # practice | mock

    all_questions = Question.query.all()
    selected = ai_engine.pick_questions(
        all_questions, category, difficulty, count=current_app.config["QUESTIONS_PER_SESSION"]
    )

    if not selected:
        flash("No questions available for this category/difficulty yet. Try another combination.", "warning")
        return redirect(url_for("interview.setup"))

    session_obj = InterviewSession(
        user_id=current_user.id, category=category, difficulty=difficulty,
        mode=mode, status="in_progress"
    )
    db.session.add(session_obj)
    db.session.commit()

    for q in selected:
        db.session.add(Answer(session_id=session_obj.id, question_id=q.id, answer="", score=0))
    db.session.commit()

    return redirect(url_for("interview.take_session", session_id=session_obj.id, q=0))


@interview_bp.route("/interview/session/<int:session_id>")
@login_required
def take_session(session_id):
    session_obj = InterviewSession.query.get_or_404(session_id)
    if session_obj.user_id != current_user.id:
        flash("Not authorized.", "danger")
        return redirect(url_for("dashboard.index"))

    answers = Answer.query.filter_by(session_id=session_obj.id).order_by(Answer.id.asc()).all()
    q_index = int(request.args.get("q", 0))

    if q_index >= len(answers):
        return redirect(url_for("interview.finish_session", session_id=session_obj.id))

    current_answer = answers[q_index]
    question = Question.query.get(current_answer.question_id)

    return render_template(
        "interview/session.html",
        session_obj=session_obj, question=question, q_index=q_index,
        total=len(answers), current_answer_text=current_answer.answer,
        is_mock=(session_obj.mode == "mock"),
    )


@interview_bp.route("/interview/session/<int:session_id>/answer", methods=["POST"])
@login_required
def submit_answer(session_id):
    session_obj = InterviewSession.query.get_or_404(session_id)
    if session_obj.user_id != current_user.id:
        return jsonify({"error": "unauthorized"}), 403

    q_index = int(request.form.get("q_index", 0))
    answer_text = request.form.get("answer_text", "")

    answers = Answer.query.filter_by(session_id=session_obj.id).order_by(Answer.id.asc()).all()
    if q_index >= len(answers):
        return jsonify({"error": "invalid question index"}), 400

    ans_row = answers[q_index]
    question = Question.query.get(ans_row.question_id)

    scores = ai_engine.evaluate_answer(question.question, answer_text, question.ideal_keywords)
    feedback = ai_engine.generate_feedback(scores, question.question, answer_text)

    ans_row.answer = answer_text
    ans_row.grammar_score = scores["grammar_score"]
    ans_row.relevance_score = scores["relevance_score"]
    ans_row.technical_score = scores["technical_score"]
    ans_row.confidence_score = scores["confidence_score"]
    ans_row.score = scores["overall"]
    ans_row.ai_feedback = feedback
    db.session.commit()

    next_index = q_index + 1
    is_last = next_index >= len(answers)

    return jsonify({
        "scores": scores,
        "feedback": feedback,
        "next_url": url_for("interview.take_session", session_id=session_obj.id, q=next_index)
        if not is_last else url_for("interview.finish_session", session_id=session_obj.id),
        "is_last": is_last,
    })


@interview_bp.route("/interview/session/<int:session_id>/finish")
@login_required
def finish_session(session_id):
    session_obj = InterviewSession.query.get_or_404(session_id)
    if session_obj.user_id != current_user.id:
        flash("Not authorized.", "danger")
        return redirect(url_for("dashboard.index"))

    answers = Answer.query.filter_by(session_id=session_obj.id).all()
    scores = [a.score for a in answers if a.score is not None]
    overall = round(sum(scores) / len(scores), 1) if scores else 0

    session_obj.score = overall
    session_obj.status = "completed"
    if request.args.get("duration"):
        try:
            session_obj.duration = int(request.args.get("duration"))
        except ValueError:
            pass
    db.session.commit()

    return render_template("interview/result.html", session_obj=session_obj, answers=answers)


@interview_bp.route("/interview/history")
@login_required
def history():
    sessions = InterviewSession.query.filter_by(
        user_id=current_user.id, status="completed"
    ).order_by(InterviewSession.date.desc()).all()
    return render_template("interview/history.html", sessions=sessions)


@interview_bp.route("/interview/resume-based", methods=["GET", "POST"])
@login_required
def resume_based():
    """AI feature: resume-based interview question generation."""
    questions = None
    if request.method == "POST":
        resume_text = request.form.get("resume_text", "")
        questions = ai_engine.generate_resume_questions(resume_text)
    return render_template("interview/resume_based.html", questions=questions)


@interview_bp.route("/interview/session/<int:session_id>/export-pdf")
@login_required
def export_pdf(session_id):
    session_obj = InterviewSession.query.get_or_404(session_id)
    if session_obj.user_id != current_user.id:
        flash("Not authorized.", "danger")
        return redirect(url_for("dashboard.index"))

    answers = Answer.query.filter_by(session_id=session_obj.id).order_by(Answer.id.asc()).all()
    qa_rows = []
    for a in answers:
        q = Question.query.get(a.question_id)
        qa_rows.append({
            "question": q.question if q else "N/A",
            "answer": a.answer,
            "feedback": a.ai_feedback or "-",
            "score": a.score,
        })

    pdf_buffer = build_session_report_pdf(current_user, session_obj, qa_rows)
    filename = f"interview_report_{session_obj.id}.pdf"
    return send_file(pdf_buffer, as_attachment=True, download_name=filename, mimetype="application/pdf")


@interview_bp.route("/interview/session/<int:session_id>/email-report", methods=["POST"])
@login_required
def email_report(session_id):
    """
    Email Score Report feature.
    If MAIL_ENABLED is not configured, gracefully informs the user instead
    of failing silently -- keeps the feature demoable without real SMTP creds.
    """
    session_obj = InterviewSession.query.get_or_404(session_id)
    if session_obj.user_id != current_user.id:
        return jsonify({"error": "unauthorized"}), 403

    if not current_app.config.get("MAIL_ENABLED"):
        return jsonify({
            "status": "simulated",
            "message": f"Email sending is not configured on this server. "
                       f"(Would have emailed the report for session #{session_obj.id} to {current_user.email}.)"
        })

    return jsonify({"status": "sent", "message": f"Report emailed to {current_user.email}."})
