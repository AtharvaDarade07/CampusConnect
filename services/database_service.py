"""Database service layer using parameterized SQL and Oracle PL/SQL objects."""
import oracledb
from db import extract_oracle_error, get_cursor, row_to_dict, rows_to_dicts

RESOURCE_TYPES = ("NOTES", "PDF", "VIDEO", "TUTORIAL", "SLIDES", "LINK")


# ---------------------------------------------------------------------------
# Student Profile & Dashboard
# ---------------------------------------------------------------------------
def get_student_profile(student_id: int) -> dict | None:
    with get_cursor() as cur:
        cur.execute(
            """
            SELECT student_id, roll_no, full_name, email, role,
                   department, semester, city, bio, is_active, created_at
            FROM STUDENT
            WHERE student_id = :sid
            """,
            {"sid": student_id},
        )
        return row_to_dict(cur)


def update_student_profile(
    student_id: int, full_name: str, department: str, semester: int, city: str, bio: str
) -> tuple[bool, str]:
    full_name = full_name.strip()
    department = department.strip()
    if not full_name or not department:
        return False, "Full name and department are required."
    if not (1 <= semester <= 8):
        return False, "Semester must be between 1 and 8."
    try:
        with get_cursor(commit=True) as cur:
            cur.execute(
                """
                UPDATE STUDENT
                SET full_name  = :full_name,
                    department = :department,
                    semester   = :semester,
                    city       = :city,
                    bio        = :bio
                WHERE student_id = :sid
                """,
                {
                    "full_name": full_name,
                    "department": department,
                    "semester": semester,
                    "city": city.strip() if city else None,
                    "bio": bio.strip() if bio else None,
                    "sid": student_id,
                },
            )
        return True, "Profile updated successfully."
    except oracledb.DatabaseError as exc:
        return False, extract_oracle_error(exc)


def get_student_dashboard_data(student_id: int) -> dict:
    with get_cursor() as cur:
        cur.execute(
            """
            SELECT * FROM V_STUDENT_ACTIVITY_SUMMARY
            WHERE student_id = :sid
            """,
            {"sid": student_id},
        )
        summary = row_to_dict(cur) or {}

        cur.execute(
            """
            SELECT c.course_id, c.course_code, c.course_name, c.department, c.semester,
                   ce.enrolled_at
            FROM COURSE_ENROLLMENT ce
            JOIN COURSE c ON c.course_id = ce.course_id
            WHERE ce.student_id = :sid
            ORDER BY ce.enrolled_at DESC
            """,
            {"sid": student_id},
        )
        enrolled_courses = rows_to_dicts(cur)

        cur.execute(
            """
            SELECT r.resource_id, r.title, r.resource_type, r.resource_url, r.created_at,
                   c.course_code, s.full_name AS author_name
            FROM "RESOURCE" r
            JOIN COURSE c ON c.course_id = r.course_id
            JOIN STUDENT s ON s.student_id = r.student_id
            JOIN COURSE_ENROLLMENT ce ON ce.course_id = r.course_id AND ce.student_id = :sid
            ORDER BY r.created_at DESC
            FETCH FIRST 5 ROWS ONLY
            """,
            {"sid": student_id},
        )
        recent_resources = rows_to_dicts(cur)

        cur.execute(
            """
            SELECT q.question_id, q.question_title, q.created_at,
                   c.course_code, s.full_name AS author_name,
                   (SELECT COUNT(*) FROM ANSWER a WHERE a.question_id = q.question_id) AS answer_count
            FROM QUESTION q
            JOIN COURSE c ON c.course_id = q.course_id
            JOIN STUDENT s ON s.student_id = q.student_id
            JOIN COURSE_ENROLLMENT ce ON ce.course_id = q.course_id AND ce.student_id = :sid
            ORDER BY q.created_at DESC
            FETCH FIRST 5 ROWS ONLY
            """,
            {"sid": student_id},
        )
        recent_questions = rows_to_dicts(cur)

        cur.execute(
            """
            SELECT sg.group_id, sg.group_name, c.course_code, gm.member_role
            FROM GROUP_MEMBER gm
            JOIN STUDY_GROUP sg ON sg.group_id = gm.group_id
            JOIN COURSE c ON c.course_id = sg.course_id
            WHERE gm.student_id = :sid
            ORDER BY gm.joined_at DESC
            FETCH FIRST 5 ROWS ONLY
            """,
            {"sid": student_id},
        )
        my_groups = rows_to_dicts(cur)

    return {
        "summary": summary,
        "enrolled_courses": enrolled_courses,
        "recent_resources": recent_resources,
        "recent_questions": recent_questions,
        "my_groups": my_groups,
    }


# ---------------------------------------------------------------------------
# Courses & Enrollment
# ---------------------------------------------------------------------------
def list_courses(student_id: int, search: str = "", department: str = "") -> list[dict]:
    query = """
        SELECT c.course_id, c.course_code, c.course_name, c.department, c.semester, c.is_active,
               CASE WHEN ce.student_id IS NOT NULL THEN 'Y' ELSE 'N' END AS is_enrolled,
               RESOURCE_COUNT_FOR_COURSE(c.course_id) AS resource_count,
               (SELECT COUNT(*) FROM COURSE_ENROLLMENT ce2 WHERE ce2.course_id = c.course_id) AS enrollment_count
        FROM COURSE c
        LEFT JOIN COURSE_ENROLLMENT ce
               ON ce.course_id = c.course_id AND ce.student_id = :sid
        WHERE c.is_active = 'Y'
    """
    params = {"sid": student_id}
    if search.strip():
        query += " AND (LOWER(c.course_code) LIKE :q OR LOWER(c.course_name) LIKE :q)"
        params["q"] = f"%{search.strip().lower()}%"
    if department.strip():
        query += " AND c.department = :dept"
        params["dept"] = department.strip()
    query += " ORDER BY c.semester, c.course_code"

    with get_cursor() as cur:
        cur.execute(query, params)
        return rows_to_dicts(cur)


def get_course_departments() -> list[str]:
    with get_cursor() as cur:
        cur.execute("SELECT DISTINCT department FROM COURSE WHERE is_active = 'Y' ORDER BY department")
        return [r[0] for r in cur.fetchall()]


def get_course_detail(course_id: int, student_id: int) -> dict | None:
    with get_cursor() as cur:
        cur.execute(
            """
            SELECT v.*,
                   IS_STUDENT_ENROLLED(:sid, v.course_id) AS is_enrolled
            FROM V_COURSE_RESOURCE_STATS v
            WHERE v.course_id = :cid
            """,
            {"sid": student_id, "cid": course_id},
        )
        course = row_to_dict(cur)
        if not course:
            return None

        cur.execute(
            """
            SELECT r.resource_id, r.title, r.resource_type, r.resource_url, r.created_at,
                   s.full_name AS author_name
            FROM "RESOURCE" r
            JOIN STUDENT s ON s.student_id = r.student_id
            WHERE r.course_id = :cid
            ORDER BY r.created_at DESC
            """,
            {"cid": course_id},
        )
        resources = rows_to_dicts(cur)

        cur.execute(
            """
            SELECT sg.group_id, sg.group_name, sg.description,
                   (SELECT COUNT(*) FROM GROUP_MEMBER gm WHERE gm.group_id = sg.group_id) AS member_count
            FROM STUDY_GROUP sg
            WHERE sg.course_id = :cid
            ORDER BY sg.created_at DESC
            """,
            {"cid": course_id},
        )
        groups = rows_to_dicts(cur)

        cur.execute(
            """
            SELECT q.question_id, q.question_title, q.created_at, s.full_name AS author_name,
                   (SELECT COUNT(*) FROM ANSWER a WHERE a.question_id = q.question_id) AS answer_count
            FROM QUESTION q
            JOIN STUDENT s ON s.student_id = q.student_id
            WHERE q.course_id = :cid
            ORDER BY q.created_at DESC
            """,
            {"cid": course_id},
        )
        questions = rows_to_dicts(cur)

    return {
        "course": course,
        "resources": resources,
        "groups": groups,
        "questions": questions,
    }


def enroll_in_course(student_id: int, course_id: int) -> tuple[bool, str]:
    try:
        with get_cursor(commit=True) as cur:
            cur.callproc("ENROLL_STUDENT", [student_id, course_id])
        return True, "Successfully enrolled in the course."
    except oracledb.DatabaseError as exc:
        return False, extract_oracle_error(exc)


def get_my_courses(student_id: int) -> list[dict]:
    with get_cursor() as cur:
        cur.execute(
            """
            SELECT c.course_id, c.course_code, c.course_name, c.department, c.semester,
                   ce.enrolled_at,
                   (SELECT COUNT(*) FROM "RESOURCE" r WHERE r.course_id = c.course_id) AS resource_count,
                   (SELECT COUNT(*) FROM STUDY_GROUP sg WHERE sg.course_id = c.course_id) AS group_count,
                   (SELECT COUNT(*) FROM QUESTION q WHERE q.course_id = c.course_id) AS question_count
            FROM COURSE_ENROLLMENT ce
            JOIN COURSE c ON c.course_id = ce.course_id
            WHERE ce.student_id = :sid
            ORDER BY c.course_code
            """,
            {"sid": student_id},
        )
        return rows_to_dicts(cur)


# ---------------------------------------------------------------------------
# Study Groups
# ---------------------------------------------------------------------------
def list_study_groups(student_id: int, course_id: int | None = None) -> list[dict]:
    query = """
        SELECT sg.group_id, sg.course_id, c.course_code, c.course_name,
               sg.group_name, sg.description, sg.created_at,
               s.full_name AS creator_name,
               (SELECT COUNT(*) FROM GROUP_MEMBER gm WHERE gm.group_id = sg.group_id) AS member_count,
               (SELECT gm.member_role FROM GROUP_MEMBER gm
                WHERE gm.group_id = sg.group_id AND gm.student_id = :sid) AS my_role,
               IS_STUDENT_ENROLLED(:sid, sg.course_id) AS is_enrolled
        FROM STUDY_GROUP sg
        JOIN COURSE c ON c.course_id = sg.course_id
        JOIN STUDENT s ON s.student_id = sg.created_by
        WHERE 1 = 1
    """
    params = {"sid": student_id}
    if course_id:
        query += " AND sg.course_id = :cid"
        params["cid"] = course_id
    query += " ORDER BY sg.created_at DESC"

    with get_cursor() as cur:
        cur.execute(query, params)
        return rows_to_dicts(cur)


def create_study_group(
    course_id: int, student_id: int, group_name: str, description: str
) -> tuple[bool, str, int | None]:
    if not group_name.strip():
        return False, "Group name is required.", None
    try:
        with get_cursor(commit=True) as cur:
            group_id_var = cur.var(int)
            cur.callproc(
                "CREATE_STUDY_GROUP",
                [course_id, student_id, group_name.strip(), description.strip() if description else "", group_id_var],
            )
            val = group_id_var.getvalue()
            gid = val[0] if isinstance(val, list) else val
            return True, "Study group created! You are automatically the group ADMIN.", int(gid)
    except oracledb.DatabaseError as exc:
        return False, extract_oracle_error(exc), None


def get_study_group_detail(group_id: int, student_id: int) -> dict | None:
    with get_cursor() as cur:
        cur.execute(
            """
            SELECT sg.group_id, sg.course_id, c.course_code, c.course_name,
                   sg.group_name, sg.description, sg.created_by, sg.created_at,
                   s.full_name AS creator_name,
                   IS_STUDENT_ENROLLED(:sid, sg.course_id) AS is_enrolled
            FROM STUDY_GROUP sg
            JOIN COURSE c ON c.course_id = sg.course_id
            JOIN STUDENT s ON s.student_id = sg.created_by
            WHERE sg.group_id = :gid
            """,
            {"sid": student_id, "gid": group_id},
        )
        group = row_to_dict(cur)
        if not group:
            return None

        cur.execute(
            """
            SELECT gm.student_id, st.roll_no, st.full_name, st.department, st.semester,
                   gm.member_role, gm.joined_at
            FROM GROUP_MEMBER gm
            JOIN STUDENT st ON st.student_id = gm.student_id
            WHERE gm.group_id = :gid
            ORDER BY CASE WHEN gm.member_role = 'ADMIN' THEN 0 ELSE 1 END, gm.joined_at
            """,
            {"gid": group_id},
        )
        members = rows_to_dicts(cur)

        cur.execute(
            """
            SELECT r.resource_id, r.title, r.resource_type, r.resource_url, r.created_at,
                   st.full_name AS author_name
            FROM "RESOURCE" r
            JOIN STUDENT st ON st.student_id = r.student_id
            WHERE r.group_id = :gid
            ORDER BY r.created_at DESC
            """,
            {"gid": group_id},
        )
        resources = rows_to_dicts(cur)

    my_membership = next((m for m in members if m["student_id"] == student_id), None)
    return {
        "group": group,
        "members": members,
        "resources": resources,
        "my_membership": my_membership,
    }


def join_study_group(group_id: int, student_id: int) -> tuple[bool, str]:
    try:
        with get_cursor(commit=True) as cur:
            cur.execute(
                """
                INSERT INTO GROUP_MEMBER (group_id, student_id, member_role)
                VALUES (:gid, :sid, 'MEMBER')
                """,
                {"gid": group_id, "sid": student_id},
            )
        return True, "Joined study group successfully."
    except oracledb.DatabaseError as exc:
        return False, extract_oracle_error(exc)


def leave_study_group(group_id: int, student_id: int) -> tuple[bool, str]:
    try:
        with get_cursor(commit=True) as cur:
            cur.callproc("LEAVE_STUDY_GROUP", [group_id, student_id])
        return True, "You have left the study group."
    except oracledb.DatabaseError as exc:
        return False, extract_oracle_error(exc)


# ---------------------------------------------------------------------------
# Resources & Bookmarks
# ---------------------------------------------------------------------------
def list_resources(
    student_id: int, course_id: int | None = None, resource_type: str = "", search: str = ""
) -> list[dict]:
    query = """
        SELECT r.resource_id, r.course_id, r.student_id, r.group_id,
               r.title, r.description, r.resource_type, r.resource_url, r.created_at,
               c.course_code, c.course_name,
               s.full_name AS author_name,
               sg.group_name,
               CASE WHEN rb.student_id IS NOT NULL THEN 'Y' ELSE 'N' END AS is_bookmarked,
               (SELECT COUNT(*) FROM RESOURCE_BOOKMARK rb2 WHERE rb2.resource_id = r.resource_id) AS bookmark_count
        FROM "RESOURCE" r
        JOIN COURSE c ON c.course_id = r.course_id
        JOIN STUDENT s ON s.student_id = r.student_id
        LEFT JOIN STUDY_GROUP sg ON sg.group_id = r.group_id
        LEFT JOIN RESOURCE_BOOKMARK rb
               ON rb.resource_id = r.resource_id AND rb.student_id = :sid
        WHERE 1 = 1
    """
    params = {"sid": student_id}
    if course_id:
        query += " AND r.course_id = :cid"
        params["cid"] = course_id
    if resource_type and resource_type in RESOURCE_TYPES:
        query += " AND r.resource_type = :rtype"
        params["rtype"] = resource_type
    if search.strip():
        query += " AND (LOWER(r.title) LIKE :q OR LOWER(NVL(r.description, '')) LIKE :q)"
        params["q"] = f"%{search.strip().lower()}%"
    query += " ORDER BY r.created_at DESC"

    with get_cursor() as cur:
        cur.execute(query, params)
        return rows_to_dicts(cur)


def share_resource(
    course_id: int,
    student_id: int,
    group_id: int | None,
    title: str,
    description: str,
    resource_type: str,
    resource_url: str,
) -> tuple[bool, str, int | None]:
    title = title.strip()
    resource_url = resource_url.strip()
    if not title or not resource_url:
        return False, "Title and resource URL are required.", None
    if resource_type not in RESOURCE_TYPES:
        return False, "Invalid resource type.", None
    if not (resource_url.lower().startswith("http://") or resource_url.lower().startswith("https://")):
        return False, "Resource URL must start with http:// or https://.", None

    try:
        with get_cursor(commit=True) as cur:
            rid_var = cur.var(int)
            cur.execute(
                """
                INSERT INTO "RESOURCE" (
                    course_id, student_id, group_id, title, description, resource_type, resource_url
                ) VALUES (
                    :cid, :sid, :gid, :title, :descr, :rtype, :rurl
                )
                RETURNING resource_id INTO :rid
                """,
                {
                    "cid": course_id,
                    "sid": student_id,
                    "gid": group_id if group_id else None,
                    "title": title,
                    "descr": description.strip() if description else None,
                    "rtype": resource_type,
                    "rurl": resource_url,
                    "rid": rid_var,
                },
            )
            val = rid_var.getvalue()
            rid = val[0] if isinstance(val, list) else val
            return True, "Resource shared successfully!", int(rid)
    except oracledb.DatabaseError as exc:
        return False, extract_oracle_error(exc), None


def get_resource_detail(resource_id: int, student_id: int) -> dict | None:
    with get_cursor() as cur:
        cur.execute(
            """
            SELECT r.*, c.course_code, c.course_name,
                   s.full_name AS author_name, s.roll_no AS author_roll,
                   sg.group_name,
                   CASE WHEN rb.student_id IS NOT NULL THEN 'Y' ELSE 'N' END AS is_bookmarked,
                   (SELECT COUNT(*) FROM RESOURCE_BOOKMARK rb2 WHERE rb2.resource_id = r.resource_id) AS bookmark_count
            FROM "RESOURCE" r
            JOIN COURSE c ON c.course_id = r.course_id
            JOIN STUDENT s ON s.student_id = r.student_id
            LEFT JOIN STUDY_GROUP sg ON sg.group_id = r.group_id
            LEFT JOIN RESOURCE_BOOKMARK rb
                   ON rb.resource_id = r.resource_id AND rb.student_id = :sid
            WHERE r.resource_id = :rid
            """,
            {"sid": student_id, "rid": resource_id},
        )
        return row_to_dict(cur)


def add_bookmark(resource_id: int, student_id: int) -> tuple[bool, str]:
    try:
        with get_cursor(commit=True) as cur:
            cur.execute(
                "INSERT INTO RESOURCE_BOOKMARK (resource_id, student_id) VALUES (:rid, :sid)",
                {"rid": resource_id, "sid": student_id},
            )
        return True, "Resource added to your bookmarks."
    except oracledb.DatabaseError as exc:
        return False, extract_oracle_error(exc)


def remove_bookmark(resource_id: int, student_id: int) -> tuple[bool, str]:
    try:
        with get_cursor(commit=True) as cur:
            cur.execute(
                "DELETE FROM RESOURCE_BOOKMARK WHERE resource_id = :rid AND student_id = :sid",
                {"rid": resource_id, "sid": student_id},
            )
        return True, "Bookmark removed."
    except oracledb.DatabaseError as exc:
        return False, extract_oracle_error(exc)


def get_my_bookmarks(student_id: int) -> list[dict]:
    with get_cursor() as cur:
        cur.execute(
            """
            SELECT r.resource_id, r.title, r.resource_type, r.resource_url, r.description,
                   c.course_id, c.course_code, c.course_name,
                   s.full_name AS author_name,
                   rb.bookmarked_at
            FROM RESOURCE_BOOKMARK rb
            JOIN "RESOURCE" r ON r.resource_id = rb.resource_id
            JOIN COURSE c ON c.course_id = r.course_id
            JOIN STUDENT s ON s.student_id = r.student_id
            WHERE rb.student_id = :sid
            ORDER BY rb.bookmarked_at DESC
            """,
            {"sid": student_id},
        )
        return rows_to_dicts(cur)


# ---------------------------------------------------------------------------
# Questions & Answers
# ---------------------------------------------------------------------------
def list_questions(
    course_id: int | None = None, unanswered_only: bool = False, search: str = ""
) -> list[dict]:
    query = """
        SELECT v.*
        FROM V_QUESTION_ANSWER_STATS v
        WHERE 1 = 1
    """
    params = {}
    if course_id:
        query += " AND v.course_id = :cid"
        params["cid"] = course_id
    if unanswered_only:
        query += " AND v.is_answered = 'N'"
    if search.strip():
        query += " AND LOWER(v.question_title) LIKE :q"
        params["q"] = f"%{search.strip().lower()}%"
    query += " ORDER BY v.created_at DESC"

    with get_cursor() as cur:
        cur.execute(query, params)
        return rows_to_dicts(cur)


def create_question(
    course_id: int, student_id: int, title: str, text: str
) -> tuple[bool, str, int | None]:
    if not title.strip() or not text.strip():
        return False, "Question title and details are required.", None
    try:
        with get_cursor(commit=True) as cur:
            qid_var = cur.var(int)
            cur.execute(
                """
                INSERT INTO QUESTION (course_id, student_id, question_title, question_text)
                VALUES (:cid, :sid, :qtitle, :qtext)
                RETURNING question_id INTO :qid
                """,
                {
                    "cid": course_id,
                    "sid": student_id,
                    "qtitle": title.strip(),
                    "qtext": text.strip(),
                    "qid": qid_var,
                },
            )
            val = qid_var.getvalue()
            qid = val[0] if isinstance(val, list) else val
            return True, "Question posted successfully!", int(qid)
    except oracledb.DatabaseError as exc:
        return False, extract_oracle_error(exc), None


def get_question_detail(question_id: int) -> dict | None:
    with get_cursor() as cur:
        cur.execute(
            """
            SELECT q.question_id, q.course_id, q.student_id, q.question_title,
                   q.question_text, q.created_at,
                   c.course_code, c.course_name,
                   s.full_name AS author_name, s.roll_no AS author_roll
            FROM QUESTION q
            JOIN COURSE c ON c.course_id = q.course_id
            JOIN STUDENT s ON s.student_id = q.student_id
            WHERE q.question_id = :qid
            """,
            {"qid": question_id},
        )
        question = row_to_dict(cur)
        if not question:
            return None

        cur.execute(
            """
            SELECT a.answer_id, a.student_id, a.answer_text, a.created_at,
                   s.full_name AS author_name, s.roll_no AS author_roll
            FROM ANSWER a
            JOIN STUDENT s ON s.student_id = a.student_id
            WHERE a.question_id = :qid
            ORDER BY a.created_at ASC
            """,
            {"qid": question_id},
        )
        answers = rows_to_dicts(cur)

    return {"question": question, "answers": answers}


def submit_answer(question_id: int, student_id: int, answer_text: str) -> tuple[bool, str]:
    if not answer_text.strip():
        return False, "Answer text cannot be empty."
    try:
        with get_cursor(commit=True) as cur:
            cur.execute(
                """
                INSERT INTO ANSWER (question_id, student_id, answer_text)
                VALUES (:qid, :sid, :atext)
                """,
                {"qid": question_id, "sid": student_id, "atext": answer_text.strip()},
            )
        return True, "Answer submitted successfully."
    except oracledb.DatabaseError as exc:
        return False, extract_oracle_error(exc)


# ---------------------------------------------------------------------------
# Admin Portal & Reports
# ---------------------------------------------------------------------------
def get_admin_dashboard_data() -> dict:
    with get_cursor() as cur:
        cur.execute(
            """
            SELECT
                (SELECT COUNT(*) FROM STUDENT WHERE role = 'STUDENT') AS total_students,
                (SELECT COUNT(*) FROM STUDENT WHERE role = 'STUDENT' AND is_active = 'Y') AS active_students,
                (SELECT COUNT(*) FROM COURSE) AS total_courses,
                (SELECT COUNT(*) FROM COURSE WHERE is_active = 'Y') AS active_courses,
                (SELECT COUNT(*) FROM "RESOURCE") AS total_resources,
                (SELECT COUNT(*) FROM QUESTION) AS total_questions,
                (SELECT COUNT(*) FROM STUDY_GROUP) AS total_groups,
                (SELECT COUNT(*) FROM ANSWER) AS total_answers
            FROM DUAL
            """
        )
        totals = row_to_dict(cur) or {}

        cur.execute("SELECT * FROM V_COURSE_RESOURCE_STATS ORDER BY enrollment_count DESC, course_code")
        course_stats = rows_to_dicts(cur)

        cur.execute(
            """
            SELECT r.resource_id, r.title, r.resource_type, c.course_code, s.full_name AS author_name, r.created_at
            FROM "RESOURCE" r
            JOIN COURSE c ON c.course_id = r.course_id
            JOIN STUDENT s ON s.student_id = r.student_id
            ORDER BY r.created_at DESC
            FETCH FIRST 5 ROWS ONLY
            """
        )
        recent_resources = rows_to_dicts(cur)

        cur.execute(
            """
            SELECT * FROM V_QUESTION_ANSWER_STATS
            ORDER BY created_at DESC
            FETCH FIRST 5 ROWS ONLY
            """
        )
        recent_questions = rows_to_dicts(cur)

    return {
        "totals": totals,
        "course_stats": course_stats,
        "recent_resources": recent_resources,
        "recent_questions": recent_questions,
    }


def admin_list_courses() -> list[dict]:
    with get_cursor() as cur:
        cur.execute("SELECT * FROM V_COURSE_RESOURCE_STATS ORDER BY is_active DESC, semester, course_code")
        return rows_to_dicts(cur)


def admin_create_course(
    course_code: str, course_name: str, department: str, semester: int
) -> tuple[bool, str]:
    if not course_code.strip() or not course_name.strip() or not department.strip():
        return False, "Course code, name, and department are required."
    if not (1 <= semester <= 8):
        return False, "Semester must be between 1 and 8."
    try:
        with get_cursor(commit=True) as cur:
            cur.execute(
                """
                INSERT INTO COURSE (course_code, course_name, department, semester, is_active)
                VALUES (:code, :name, :dept, :sem, 'Y')
                """,
                {
                    "code": course_code.strip().upper(),
                    "name": course_name.strip(),
                    "dept": department.strip(),
                    "sem": semester,
                },
            )
        return True, f"Course {course_code.strip().upper()} created."
    except oracledb.DatabaseError as exc:
        return False, extract_oracle_error(exc)


def admin_update_course(
    course_id: int, course_name: str, department: str, semester: int
) -> tuple[bool, str]:
    if not course_name.strip() or not department.strip():
        return False, "Course name and department are required."
    if not (1 <= semester <= 8):
        return False, "Semester must be between 1 and 8."
    try:
        with get_cursor(commit=True) as cur:
            cur.execute(
                """
                UPDATE COURSE
                SET course_name = :name, department = :dept, semester = :sem
                WHERE course_id = :cid
                """,
                {
                    "name": course_name.strip(),
                    "dept": department.strip(),
                    "sem": semester,
                    "cid": course_id,
                },
            )
        return True, "Course updated."
    except oracledb.DatabaseError as exc:
        return False, extract_oracle_error(exc)


def admin_toggle_course_status(course_id: int) -> tuple[bool, str]:
    try:
        with get_cursor(commit=True) as cur:
            cur.execute(
                """
                UPDATE COURSE
                SET is_active = CASE WHEN is_active = 'Y' THEN 'N' ELSE 'Y' END
                WHERE course_id = :cid
                """,
                {"cid": course_id},
            )
        return True, "Course status updated."
    except oracledb.DatabaseError as exc:
        return False, extract_oracle_error(exc)


def admin_list_students(search: str = "") -> list[dict]:
    query = """
        SELECT * FROM V_STUDENT_ACTIVITY_SUMMARY
        WHERE 1 = 1
    """
    params = {}
    if search.strip():
        query += " AND (LOWER(full_name) LIKE :q OR UPPER(roll_no) LIKE :uq OR LOWER(email) LIKE :q)"
        params["q"] = f"%{search.strip().lower()}%"
        params["uq"] = f"%{search.strip().upper()}%"
    query += " ORDER BY role, roll_no"

    with get_cursor() as cur:
        cur.execute(query, params)
        return rows_to_dicts(cur)


def admin_toggle_student_status(student_id: int, acting_admin_id: int) -> tuple[bool, str]:
    if student_id == acting_admin_id:
        return False, "You cannot deactivate your own administrator account."
    try:
        with get_cursor(commit=True) as cur:
            cur.execute(
                """
                UPDATE STUDENT
                SET is_active = CASE WHEN is_active = 'Y' THEN 'N' ELSE 'Y' END
                WHERE student_id = :sid
                """,
                {"sid": student_id},
            )
        return True, "Student account status updated (historical records preserved)."
    except oracledb.DatabaseError as exc:
        return False, extract_oracle_error(exc)


def get_system_reports() -> dict:
    """Execute the 5 SRS Section 5.7 analytical reports."""
    with get_cursor() as cur:
        # 1. Course Enrollment Report
        cur.execute(
            """
            SELECT c.course_id, c.course_code, c.course_name, c.department, c.semester, c.is_active,
                   COUNT(ce.student_id) AS enrolled_students
            FROM COURSE c
            LEFT JOIN COURSE_ENROLLMENT ce ON ce.course_id = c.course_id
            GROUP BY c.course_id, c.course_code, c.course_name, c.department, c.semester, c.is_active
            ORDER BY enrolled_students DESC, c.course_code
            """
        )
        enrollment_report = rows_to_dicts(cur)

        # 2. Top 5 Most Bookmarked Resources
        cur.execute(
            """
            SELECT r.resource_id, r.title, r.resource_type, c.course_code, s.full_name AS shared_by,
                   COUNT(rb.student_id) AS bookmark_count
            FROM "RESOURCE" r
            JOIN COURSE c ON c.course_id = r.course_id
            JOIN STUDENT s ON s.student_id = r.student_id
            LEFT JOIN RESOURCE_BOOKMARK rb ON rb.resource_id = r.resource_id
            GROUP BY r.resource_id, r.title, r.resource_type, c.course_code, s.full_name
            ORDER BY bookmark_count DESC, r.resource_id
            FETCH FIRST 5 ROWS ONLY
            """
        )
        top_bookmarked = rows_to_dicts(cur)

        # 3. Unanswered Questions
        cur.execute(
            """
            SELECT q.question_id, c.course_code, c.course_name, s.full_name AS asked_by,
                   q.question_title, q.created_at
            FROM QUESTION q
            JOIN COURSE c ON c.course_id = q.course_id
            JOIN STUDENT s ON s.student_id = q.student_id
            LEFT JOIN ANSWER a ON a.question_id = q.question_id
            WHERE a.answer_id IS NULL
            ORDER BY q.created_at DESC
            """
        )
        unanswered_questions = rows_to_dicts(cur)

        # 4. Student Contribution Report
        cur.execute(
            """
            SELECT s.student_id, s.roll_no, s.full_name, s.department,
                   (SELECT COUNT(*) FROM "RESOURCE" r WHERE r.student_id = s.student_id) AS resources_shared,
                   (SELECT COUNT(*) FROM ANSWER a     WHERE a.student_id = s.student_id) AS answers_submitted,
                   (SELECT COUNT(*) FROM QUESTION q   WHERE q.student_id = s.student_id) AS questions_asked
            FROM STUDENT s
            WHERE s.role = 'STUDENT'
            ORDER BY (
                (SELECT COUNT(*) FROM "RESOURCE" r WHERE r.student_id = s.student_id) +
                (SELECT COUNT(*) FROM ANSWER a     WHERE a.student_id = s.student_id)
            ) DESC, s.roll_no
            """
        )
        student_contributions = rows_to_dicts(cur)

        # 5. Study Group Report
        cur.execute(
            """
            SELECT sg.group_id, sg.group_name, c.course_code, c.course_name,
                   s.full_name AS creator_name, COUNT(gm.student_id) AS member_count
            FROM STUDY_GROUP sg
            JOIN COURSE c ON c.course_id = sg.course_id
            JOIN STUDENT s ON s.student_id = sg.created_by
            JOIN GROUP_MEMBER gm ON gm.group_id = sg.group_id
            GROUP BY sg.group_id, sg.group_name, c.course_code, c.course_name, s.full_name
            HAVING COUNT(gm.student_id) >= 1
            ORDER BY member_count DESC, sg.group_name
            """
        )
        study_group_report = rows_to_dicts(cur)

    return {
        "enrollment_report": enrollment_report,
        "top_bookmarked": top_bookmarked,
        "unanswered_questions": unanswered_questions,
        "student_contributions": student_contributions,
        "study_group_report": study_group_report,
    }
