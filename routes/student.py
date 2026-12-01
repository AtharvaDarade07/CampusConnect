"""Student dashboard, profile, and personal academic reports routes."""
from flask import Blueprint, flash, redirect, render_template, request, session, url_for
from services import database_service as db_svc
from services.decorators import login_required

student_bp = Blueprint("student", __name__)


@student_bp.route("/dashboard")
@login_required
def dashboard():
    data = db_svc.get_student_dashboard_data(session["student_id"])
    return render_template("student_dashboard.html", **data)


@student_bp.route("/profile", methods=["GET", "POST"])
@login_required
def profile():
    sid = session["student_id"]
    if request.method == "POST":
        full_name = request.form.get("full_name", "")
        department = request.form.get("department", "")
        city = request.form.get("city", "")
        bio = request.form.get("bio", "")
        try:
            semester = int(request.form.get("semester", "0"))
        except ValueError:
            semester = 0

        ok, msg = db_svc.update_student_profile(sid, full_name, department, semester, city, bio)
        if ok:
            session["full_name"] = full_name.strip()
            session["department"] = department.strip()
            session["semester"] = semester
            flash(msg, "success")
            return redirect(url_for("student.profile"))
        flash(msg, "danger")

    student = db_svc.get_student_profile(sid)
    return render_template("profile.html", student=student)


@student_bp.route("/reports")
@login_required
def reports():
    sid = session["student_id"]
    dashboard_data = db_svc.get_student_dashboard_data(sid)
    system_reports = db_svc.get_system_reports()
    return render_template(
        "student_reports.html",
        summary=dashboard_data["summary"],
        enrolled_courses=dashboard_data["enrolled_courses"],
        top_bookmarked=system_reports["top_bookmarked"],
        unanswered_questions=system_reports["unanswered_questions"],
    )
