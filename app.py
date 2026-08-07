"""
app.py
------
Entry point for the AI Interview Preparation Platform.

Run with:
    python app.py

This creates the Flask app, registers all blueprints, and (on first run)
initializes the SQLite database with schema + seed demo data.
"""

import os
from flask import Flask, render_template, redirect, url_for
from flask_login import current_user

from config import Config
from extensions import db, login_manager


def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    os.makedirs(os.path.join(app.root_path, "instance"), exist_ok=True)

    db.init_app(app)
    login_manager.init_app(app)

    from models import User

    @login_manager.user_loader
    def load_user(user_id):
        return User.query.get(int(user_id))

    # ---- Register blueprints ----
    from routes.auth import auth_bp
    from routes.dashboard import dashboard_bp
    from routes.interview import interview_bp
    from routes.coding import coding_bp
    from routes.admin import admin_bp
    from routes.api import api_bp

    app.register_blueprint(auth_bp)
    app.register_blueprint(dashboard_bp)
    app.register_blueprint(interview_bp)
    app.register_blueprint(coding_bp)
    app.register_blueprint(admin_bp)
    app.register_blueprint(api_bp)

    # ---- Root route ----
    @app.route("/")
    def home():
        if current_user.is_authenticated:
            if current_user.is_admin():
                return redirect(url_for("admin.index"))
            return redirect(url_for("dashboard.index"))
        return render_template("home.html")

    # ---- Error handlers ----
    @app.errorhandler(404)
    def not_found(e):
        return render_template("errors/404.html"), 404

    @app.errorhandler(403)
    def forbidden(e):
        return render_template("errors/403.html"), 403

    @app.errorhandler(500)
    def server_error(e):
        return render_template("errors/500.html"), 500

    # ---- Template context ----
    @app.context_processor
    def inject_globals():
        return {"app_name": "AI Interview Preparation Platform"}

    return app


app = create_app()

if __name__ == "__main__":
    with app.app_context():
        db.create_all()
        from models import User
        if User.query.count() == 0:
            from seed_data import seed_all
            seed_all(db)
            print("Database seeded with demo data:")
            print("  Admin   -> admin@example.com / admin123")
            print("  Student -> student@example.com / student123")

    app.run(debug=True, host="0.0.0.0", port=5000)
