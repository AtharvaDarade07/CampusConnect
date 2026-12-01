"""Study groups, membership, and group details routes."""
from flask import Blueprint, abort, flash, redirect, render_template, request, session, url_for
from services import database_service as db_svc
from services.decorators import login_required

groups_bp = Blueprint("groups", __name__)


@groups_bp.route("/groups", methods=["GET", "POST"])
@login_required
def list_or_create():
    sid = session["student_id"]
    if request.method == "POST":
        try:
            course_id = int(request.form.get("course_id", "0"))
        except ValueError:
            course_id = 0
        group_name = request.form.get("group_name", "")
        description = request.form.get("description", "")

        ok, msg, gid = db_svc.create_study_group(course_id, sid, group_name, description)
        flash(msg, "success" if ok else "danger")
        if ok and gid:
            return redirect(url_for("groups.detail", group_id=gid))
        return redirect(url_for("groups.list_or_create"))

    try:
        course_id = int(request.args.get("course_id", "0")) or None
    except ValueError:
        course_id = None

    groups = db_svc.list_study_groups(sid, course_id=course_id)
    my_courses = db_svc.get_my_courses(sid)
    all_courses = db_svc.list_courses(sid)
    return render_template(
        "groups.html",
        groups=groups,
        my_courses=my_courses,
        all_courses=all_courses,
        selected_course_id=course_id,
    )


@groups_bp.route("/groups/<int:group_id>")
@login_required
def detail(group_id: int):
    data = db_svc.get_study_group_detail(group_id, session["student_id"])
    if not data:
        abort(404)
    return render_template("group_detail.html", **data)


@groups_bp.route("/groups/<int:group_id>/join", methods=["POST"])
@login_required
def join(group_id: int):
    ok, msg = db_svc.join_study_group(group_id, session["student_id"])
    flash(msg, "success" if ok else "danger")
    return redirect(url_for("groups.detail", group_id=group_id))


@groups_bp.route("/groups/<int:group_id>/leave", methods=["POST"])
@login_required
def leave(group_id: int):
    ok, msg = db_svc.leave_study_group(group_id, session["student_id"])
    flash(msg, "success" if ok else "danger")
    return redirect(url_for("groups.detail", group_id=group_id))
