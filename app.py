"""CampusConnect Flask application entry point."""
from flask import Flask, abort, flash, redirect, render_template, request, url_for
from config import Config
from db import init_pool
from routes.admin import admin_bp
from routes.auth import auth_bp
from routes.courses import courses_bp
from routes.questions import questions_bp
from routes.resources import resources_bp
from routes.student import student_bp
from routes.study_groups import groups_bp
from services.decorators import get_csrf_token, validate_csrf


def create_app() -> Flask:
    app = Flask(__name__)
    app.config.from_object(Config)

    # Initialize Oracle connection pool on startup
    init_pool()

    # Expose CSRF token helper to all Jinja2 templates
    app.jinja_env.globals["csrf_token"] = get_csrf_token

    @app.before_request
    def check_csrf():
        if request.method in ("POST", "PUT", "DELETE", "PATCH"):
            if not validate_csrf():
                flash("Your session form token expired or was invalid. Please try again.", "warning")
                return redirect(request.referrer or url_for("auth.index"))

    # Register modular blueprints
    app.register_blueprint(auth_bp)
    app.register_blueprint(student_bp)
    app.register_blueprint(courses_bp)
    app.register_blueprint(groups_bp)
    app.register_blueprint(resources_bp)
    app.register_blueprint(questions_bp)
    app.register_blueprint(admin_bp)

    @app.errorhandler(404)
    def not_found(_err):
        return render_template("error.html", code=404, message="The requested page was not found."), 404

    @app.errorhandler(500)
    def server_error(_err):
        return render_template("error.html", code=500, message="An unexpected server error occurred."), 500

    return app


app = create_app()

if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=True)
