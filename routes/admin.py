"""Administrator portal routes (role-protected)."""
from flask import Blueprint, flash, redirect, render_template, request, session, url_for
from services import database_service as db_svc
from services.decorators import admin_required

admin_bp = Blueprint("admin", __name__, url_prefix="/admin")


@admin_bp.route("")
@admin_required
def dashboard():
    data = db_svc.get_admin_dashboard_data()
    return render_template("admin_dashboard.html", **data)


@admin_bp.route("/courses", methods=["GET", "POST"])
@admin_required
def courses():
    if request.method == "POST":
        action = request.form.get("action", "create")
        if action == "create":
            code = request.form.get("course_code", "")
            name = request.form.get("course_name", "")
            dept = request.form.get("department", "")
            try:
                sem = int(request.form.get("semester", "0"))
            except ValueError:
                sem = 0
            ok, msg = db_svc.admin_create_course(code, name, dept, sem)
            flash(msg, "success" if ok else "danger")
        elif action == "update":
            try:
                cid = int(request.form.get("course_id", "0"))
                sem = int(request.form.get("semester", "0"))
            except ValueError:
                cid, sem = 0, 0
            name = request.form.get("course_name", "")
            dept = request.form.get("department", "")
            ok, msg = db_svc.admin_update_course(cid, name, dept, sem)
            flash(msg, "success" if ok else "danger")
        elif action == "toggle":
            try:
                cid = int(request.form.get("course_id", "0"))
            except ValueError:
                cid = 0
            ok, msg = db_svc.admin_toggle_course_status(cid)
            flash(msg, "info" if ok else "danger")
        return redirect(url_for("admin.courses"))

    course_list = db_svc.admin_list_courses()
    return render_template("admin_courses.html", courses=course_list)


@admin_bp.route("/students", methods=["GET", "POST"])
@admin_required
def students():
    if request.method == "POST":
        try:
            sid = int(request.form.get("student_id", "0"))
        except ValueError:
            sid = 0
        ok, msg = db_svc.admin_toggle_student_status(sid, session["student_id"])
        flash(msg, "info" if ok else "danger")
        return redirect(url_for("admin.students"))

    search = request.args.get("q", "")
    student_list = db_svc.admin_list_students(search=search)
    return render_template("admin_students.html", students=student_list, search=search)


@admin_bp.route("/reports")
@admin_required
def reports():
    report_data = db_svc.get_system_reports()
    return render_template("admin_reports.html", **report_data)
