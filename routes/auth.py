"""Authentication and public landing routes."""
from flask import Blueprint, flash, redirect, render_template, request, session, url_for
from services.auth_service import authenticate_user, register_student
from services.decorators import get_csrf_token

auth_bp = Blueprint("auth", __name__)


@auth_bp.route("/")
def index():
    if session.get("student_id"):
        if session.get("role") == "ADMIN":
            return redirect(url_for("admin.dashboard"))
        return redirect(url_for("student.dashboard"))
    return render_template("index.html")


@auth_bp.route("/register", methods=["GET", "POST"])
def register():
    if session.get("student_id"):
        return redirect(url_for("auth.index"))

    if request.method == "POST":
        roll_no = request.form.get("roll_no", "")
        full_name = request.form.get("full_name", "")
        email = request.form.get("email", "")
        department = request.form.get("department", "")
        city = request.form.get("city", "")
        bio = request.form.get("bio", "")
        password = request.form.get("password", "")
        confirm_password = request.form.get("confirm_password", "")

        try:
            semester = int(request.form.get("semester", "0"))
        except ValueError:
            semester = 0

        if password != confirm_password:
            flash("Passwords do not match.", "danger")
            return render_template("register.html", form=request.form), 400

        ok, msg, _ = register_student(
            roll_no=roll_no,
            full_name=full_name,
            email=email,
            password=password,
            department=department,
            semester=semester,
            city=city,
            bio=bio,
        )
        if ok:
            flash(msg, "success")
            return redirect(url_for("auth.login"))
        flash(msg, "danger")
        return render_template("register.html", form=request.form), 400

    return render_template("register.html", form={})


@auth_bp.route("/login", methods=["GET", "POST"])
def login():
    if session.get("student_id"):
        return redirect(url_for("auth.index"))

    if request.method == "POST":
        identifier = request.form.get("identifier", "")
        password = request.form.get("password", "")
        ok, msg, user = authenticate_user(identifier, password)
        if ok and user:
            session.clear()
            session.permanent = True
            session["student_id"] = user["student_id"]
            session["roll_no"] = user["roll_no"]
            session["full_name"] = user["full_name"]
            session["email"] = user["email"]
            session["role"] = user["role"]
            session["department"] = user["department"]
            session["semester"] = user["semester"]
            get_csrf_token()
            flash(f"Welcome back, {user['full_name']}!", "success")
            if user["role"] == "ADMIN":
                return redirect(url_for("admin.dashboard"))
            return redirect(url_for("student.dashboard"))

        flash(msg, "danger")
        return render_template("login.html", identifier=identifier), 401

    return render_template("login.html", identifier="")


@auth_bp.route("/logout", methods=["POST"])
def logout():
    session.clear()
    flash("You have been logged out securely.", "info")
    return redirect(url_for("auth.login"))
