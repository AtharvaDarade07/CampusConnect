"""Academic Resource Library, Share Resource, and Bookmarks routes."""
from flask import Blueprint, abort, flash, redirect, render_template, request, session, url_for
from services import database_service as db_svc
from services.decorators import login_required

resources_bp = Blueprint("resources", __name__)


@resources_bp.route("/resources")
@login_required
def library():
    sid = session["student_id"]
    try:
        course_id = int(request.args.get("course_id", "0")) or None
    except ValueError:
        course_id = None
    resource_type = request.args.get("type", "").upper()
    search = request.args.get("q", "")

    resources = db_svc.list_resources(
        sid, course_id=course_id, resource_type=resource_type, search=search
    )
    courses = db_svc.list_courses(sid)
    return render_template(
        "resources.html",
        resources=resources,
        courses=courses,
        resource_types=db_svc.RESOURCE_TYPES,
        selected_course_id=course_id,
        selected_type=resource_type,
        search=search,
    )


@resources_bp.route("/resources/new", methods=["GET", "POST"])
@login_required
def share():
    sid = session["student_id"]
    if request.method == "POST":
        try:
            course_id = int(request.form.get("course_id", "0"))
        except ValueError:
            course_id = 0
        try:
            group_id = int(request.form.get("group_id", "0")) or None
        except ValueError:
            group_id = None

        title = request.form.get("title", "")
        description = request.form.get("description", "")
        resource_type = request.form.get("resource_type", "").upper()
        resource_url = request.form.get("resource_url", "")

        ok, msg, rid = db_svc.share_resource(
            course_id=course_id,
            student_id=sid,
            group_id=group_id,
            title=title,
            description=description,
            resource_type=resource_type,
            resource_url=resource_url,
        )
        flash(msg, "success" if ok else "danger")
        if ok and rid:
            return redirect(url_for("resources.detail", resource_id=rid))

    my_courses = db_svc.get_my_courses(sid)
    groups = db_svc.list_study_groups(sid)
    return render_template(
        "share_resource.html",
        my_courses=my_courses,
        groups=groups,
        resource_types=db_svc.RESOURCE_TYPES,
    )


@resources_bp.route("/resources/<int:resource_id>")
@login_required
def detail(resource_id: int):
    resource = db_svc.get_resource_detail(resource_id, session["student_id"])
    if not resource:
        abort(404)
    return render_template("resource_detail.html", resource=resource)


@resources_bp.route("/resources/<int:resource_id>/bookmark", methods=["POST"])
@login_required
def bookmark(resource_id: int):
    ok, msg = db_svc.add_bookmark(resource_id, session["student_id"])
    flash(msg, "success" if ok else "warning")
    next_url = request.form.get("next") or url_for("resources.detail", resource_id=resource_id)
    return redirect(next_url)


@resources_bp.route("/resources/<int:resource_id>/bookmark/remove", methods=["POST"])
@login_required
def remove_bookmark(resource_id: int):
    ok, msg = db_svc.remove_bookmark(resource_id, session["student_id"])
    flash(msg, "info" if ok else "danger")
    next_url = request.form.get("next") or url_for("resources.bookmarks")
    return redirect(next_url)


@resources_bp.route("/bookmarks")
@login_required
def bookmarks():
    items = db_svc.get_my_bookmarks(session["student_id"])
    return render_template("bookmarks.html", bookmarks=items)
