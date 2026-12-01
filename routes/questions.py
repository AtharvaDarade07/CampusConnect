"""Questions and Answers routes."""
from flask import Blueprint, abort, flash, redirect, render_template, request, session, url_for
from services import database_service as db_svc
from services.decorators import login_required

questions_bp = Blueprint("questions", __name__)


@questions_bp.route("/questions", methods=["GET", "POST"])
@login_required
def board():
    sid = session["student_id"]
    if request.method == "POST":
        try:
            course_id = int(request.form.get("course_id", "0"))
        except ValueError:
            course_id = 0
        title = request.form.get("question_title", "")
        text = request.form.get("question_text", "")
        ok, msg, qid = db_svc.create_question(course_id, sid, title, text)
        flash(msg, "success" if ok else "danger")
        if ok and qid:
            return redirect(url_for("questions.detail", question_id=qid))
        return redirect(url_for("questions.board"))

    try:
        course_id = int(request.args.get("course_id", "0")) or None
    except ValueError:
        course_id = None
    unanswered_only = request.args.get("unanswered") == "1"
    search = request.args.get("q", "")

    questions = db_svc.list_questions(
        course_id=course_id, unanswered_only=unanswered_only, search=search
    )
    all_courses = db_svc.list_courses(sid)
    my_courses = db_svc.get_my_courses(sid)
    return render_template(
        "questions.html",
        questions=questions,
        all_courses=all_courses,
        my_courses=my_courses,
        selected_course_id=course_id,
        unanswered_only=unanswered_only,
        search=search,
    )


@questions_bp.route("/questions/<int:question_id>")
@login_required
def detail(question_id: int):
    data = db_svc.get_question_detail(question_id)
    if not data:
        abort(404)
    return render_template("question_detail.html", **data)


@questions_bp.route("/questions/<int:question_id>/answers", methods=["POST"])
@login_required
def post_answer(question_id: int):
    answer_text = request.form.get("answer_text", "")
    ok, msg = db_svc.submit_answer(question_id, session["student_id"], answer_text)
    flash(msg, "success" if ok else "danger")
    return redirect(url_for("questions.detail", question_id=question_id))
