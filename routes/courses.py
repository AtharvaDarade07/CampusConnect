"""Course catalogue, enrollment, and My Courses routes."""
from flask import Blueprint, abort, flash, redirect, render_template, request, session, url_for
from services import database_service as db_svc
from services.decorators import login_required

courses_bp = Blueprint("courses", __name__)


@courses_bp.route("/courses")
@login_required
def catalogue():
    search = request.args.get("q", "")
    department = request.args.get("department", "")
    courses = db_svc.list_courses(session["student_id"], search=search, department=department)
    departments = db_svc.get_course_departments()
    return render_template(
        "courses.html",
        courses=courses,
        departments=departments,
        search=search,
        selected_department=department,
    )


@courses_bp.route("/courses/<int:course_id>")
@login_required
def detail(course_id: int):
    data = db_svc.get_course_detail(course_id, session["student_id"])
    if not data:
        abort(404)
    return render_template("course_detail.html", **data)


@courses_bp.route("/courses/<int:course_id>/enroll", methods=["POST"])
@login_required
def enroll(course_id: int):
    ok, msg = db_svc.enroll_in_course(session["student_id"], course_id)
    flash(msg, "success" if ok else "danger")
    next_url = request.form.get("next") or url_for("courses.catalogue")
    return redirect(next_url)


@courses_bp.route("/my-courses")
@login_required
def my_courses():
    courses = db_svc.get_my_courses(session["student_id"])
    return render_template("my_courses.html", courses=courses)
