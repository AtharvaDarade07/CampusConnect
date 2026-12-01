"""Security decorators and CSRF protection helpers."""
import hmac
import secrets
from functools import wraps
from flask import abort, flash, redirect, request, session, url_for


def get_csrf_token() -> str:
    """Return the current session's CSRF token, generating one if absent."""
    if "csrf_token" not in session:
        session["csrf_token"] = secrets.token_hex(32)
    return session["csrf_token"]


def validate_csrf() -> bool:
    """Validate CSRF token on state-changing requests."""
    token = request.form.get("csrf_token") or request.headers.get("X-CSRFToken", "")
    expected = session.get("csrf_token", "")
    if not token or not expected:
        return False
    return hmac.compare_digest(token, expected)


def login_required(view):
    """Ensure user is authenticated."""
    @wraps(view)
    def wrapped(*args, **kwargs):
        if not session.get("student_id"):
            flash("Please log in to access CampusConnect.", "warning")
            return redirect(url_for("auth.login"))
        return view(*args, **kwargs)
    return wrapped


def admin_required(view):
    """Ensure user is authenticated with ADMIN role."""
    @wraps(view)
    def wrapped(*args, **kwargs):
        if not session.get("student_id"):
            flash("Please log in to continue.", "warning")
            return redirect(url_for("auth.login"))
        if session.get("role") != "ADMIN":
            flash("Administrator access is required for that page.", "danger")
            return redirect(url_for("student.dashboard"))
        return view(*args, **kwargs)
    return wrapped
