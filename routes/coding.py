"""
routes/coding.py
-----------------
Module 5: Coding Interview Module — list problems, online editor,
run code, compare expected vs actual output.
"""

from flask import Blueprint, render_template, request, jsonify
from flask_login import login_required, current_user

from extensions import db
from models import CodingQuestion, CodingSubmission
from utils.code_runner import run_python_code, compare_output
from config import Config

coding_bp = Blueprint("coding", __name__)


@coding_bp.route("/coding")
@login_required
def list_problems():
    difficulty = request.args.get("difficulty")
    search = request.args.get("search", "").strip()

    query = CodingQuestion.query
    if difficulty:
        query = query.filter_by(difficulty=difficulty)
    if search:
        query = query.filter(CodingQuestion.title.ilike(f"%{search}%"))

    problems = query.order_by(CodingQuestion.id.asc()).all()
    return render_template("coding/list.html", problems=problems, difficulty=difficulty, search=search)


@coding_bp.route("/coding/<int:question_id>")
@login_required
def editor(question_id):
    problem = CodingQuestion.query.get_or_404(question_id)
    last_submission = (
        CodingSubmission.query.filter_by(user_id=current_user.id, coding_question_id=question_id)
        .order_by(CodingSubmission.created_at.desc())
        .first()
    )
    return render_template("coding/editor.html", problem=problem, last_submission=last_submission)


@coding_bp.route("/coding/<int:question_id>/run", methods=["POST"])
@login_required
def run_code(question_id):
    problem = CodingQuestion.query.get_or_404(question_id)
    code = request.json.get("code", "") if request.is_json else request.form.get("code", "")

    result = run_python_code(code, stdin_data=problem.sample_input or "", timeout=Config.CODE_EXEC_TIMEOUT_SECONDS)

    if result["error"] and result["timed_out"]:
        return jsonify({"stdout": "", "stderr": "Execution timed out.", "passed": False})

    passed = compare_output(result["stdout"], problem.sample_output or "")

    submission = CodingSubmission(
        user_id=current_user.id, coding_question_id=problem.id,
        code=code, output=result["stdout"], passed=passed,
    )
    db.session.add(submission)
    db.session.commit()

    return jsonify({
        "stdout": result["stdout"],
        "stderr": result["stderr"],
        "expected": problem.sample_output,
        "passed": passed,
    })
