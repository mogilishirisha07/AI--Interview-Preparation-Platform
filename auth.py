"""
routes/auth.py
---------------
Handles Student Registration, Login, Logout, Forgot Password and
Profile Management.
"""

from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_user, logout_user, login_required, current_user
from werkzeug.security import generate_password_hash

from extensions import db
from models import User

auth_bp = Blueprint("auth", __name__)


@auth_bp.route("/register", methods=["GET", "POST"])
def register():
    if current_user.is_authenticated:
        return redirect(url_for("dashboard.index"))

    if request.method == "POST":
        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        confirm = request.form.get("confirm_password", "")
        college = request.form.get("college", "").strip()
        branch = request.form.get("branch", "").strip()

        if not name or not email or not password:
            flash("All required fields must be filled.", "danger")
            return redirect(url_for("auth.register"))

        if password != confirm:
            flash("Passwords do not match.", "danger")
            return redirect(url_for("auth.register"))

        if User.query.filter_by(email=email).first():
            flash("An account with this email already exists.", "danger")
            return redirect(url_for("auth.register"))

        user = User(name=name, email=email, role="student", college=college, branch=branch)
        user.set_password(password)
        db.session.add(user)
        db.session.commit()

        flash("Registration successful! Please log in.", "success")
        return redirect(url_for("auth.login"))

    return render_template("auth/register.html")


@auth_bp.route("/login", methods=["GET", "POST"])
def login():
    if current_user.is_authenticated:
        return redirect(url_for("dashboard.index"))

    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        remember = bool(request.form.get("remember"))

        user = User.query.filter_by(email=email).first()
        if user and user.check_password(password):
            login_user(user, remember=remember)
            flash(f"Welcome back, {user.name}!", "success")
            next_page = request.args.get("next")
            if user.is_admin():
                return redirect(next_page or url_for("admin.index"))
            return redirect(next_page or url_for("dashboard.index"))

        flash("Invalid email or password.", "danger")

    return render_template("auth/login.html")


@auth_bp.route("/logout")
@login_required
def logout():
    logout_user()
    flash("You have been logged out.", "info")
    return redirect(url_for("auth.login"))


@auth_bp.route("/forgot-password", methods=["GET", "POST"])
def forgot_password():
    """
    Simplified in-app 'forgot password' flow suitable for an academic project:
    verifies the email exists, then lets the user set a new password directly.
    (In production this would send a tokenized email reset link.)
    """
    if request.method == "POST":
        step = request.form.get("step")

        if step == "verify":
            email = request.form.get("email", "").strip().lower()
            user = User.query.filter_by(email=email).first()
            if not user:
                flash("No account found with that email.", "danger")
                return redirect(url_for("auth.forgot_password"))
            return render_template("auth/forgot_password.html", verified_email=email)

        elif step == "reset":
            email = request.form.get("email", "").strip().lower()
            new_password = request.form.get("new_password", "")
            confirm_password = request.form.get("confirm_password", "")
            user = User.query.filter_by(email=email).first()

            if not user:
                flash("Something went wrong, please try again.", "danger")
                return redirect(url_for("auth.forgot_password"))
            if new_password != confirm_password or len(new_password) < 6:
                flash("Passwords must match and be at least 6 characters.", "danger")
                return render_template("auth/forgot_password.html", verified_email=email)

            user.password = generate_password_hash(new_password)
            db.session.commit()
            flash("Password reset successful. Please log in.", "success")
            return redirect(url_for("auth.login"))

    return render_template("auth/forgot_password.html", verified_email=None)


@auth_bp.route("/profile", methods=["GET", "POST"])
@login_required
def profile():
    if request.method == "POST":
        current_user.name = request.form.get("name", current_user.name).strip()
        current_user.college = request.form.get("college", "").strip()
        current_user.branch = request.form.get("branch", "").strip()
        current_user.target_role = request.form.get("target_role", "").strip()
        db.session.commit()
        flash("Profile updated successfully.", "success")
        return redirect(url_for("auth.profile"))

    return render_template("auth/profile.html")


@auth_bp.route("/toggle-dark-mode", methods=["POST"])
@login_required
def toggle_dark_mode():
    current_user.dark_mode = not current_user.dark_mode
    db.session.commit()
    return {"dark_mode": current_user.dark_mode}
