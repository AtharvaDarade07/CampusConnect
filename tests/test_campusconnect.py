"""
End-to-end integration test suite for CampusConnect (18 scenarios)
against live Oracle AI Database 26ai Free (CAMPUSCONNECT@localhost:1521/FREEPDB1).
Cleans up only the temporary test records it creates.
"""
import re
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from werkzeug.security import generate_password_hash
from app import app
from db import get_cursor, verify_connection


def extract_csrf(html_bytes: bytes) -> str:
    html = html_bytes.decode("utf-8", errors="ignore")
    m = re.search(r'name="csrf_token"\s+value="([^"]+)"', html)
    return m.group(1) if m else ""


def run_tests():
    results = []
    test_roll = "TEST99001"
    test_email = "test99001@vit.edu"
    test_roll2 = "TEST99002"
    test_email2 = "test99002@vit.edu"
    test_course_code = "TST999"
    orig_admin_hash = None

    def record(name, passed, detail=""):
        status = "PASS" if passed else "FAIL"
        results.append((name, status, detail))
        print(f"[{status}] {name}" + (f" -> {detail}" if detail else ""))
        if not passed:
            raise AssertionError(f"Test failed: {name} ({detail})")

    try:
        # 1. Database connection
        ctx = verify_connection()
        record(
            "1. Database connection",
            ctx.get("current_user") == "CAMPUSCONNECT"
            and ctx.get("current_schema") == "CAMPUSCONNECT"
            and ctx.get("con_name") == "FREEPDB1",
            str(ctx),
        )

        # Clean any leftover test rows from a prior aborted run
        with get_cursor(commit=True) as cur:
            cur.execute("DELETE FROM STUDENT WHERE roll_no IN (:1, :2)", [test_roll, test_roll2])
            cur.execute("DELETE FROM COURSE WHERE course_code = :1", [test_course_code])

        client = app.test_client()

        # Public landing page check
        resp = client.get("/")
        record("0. Public landing page", resp.status_code == 200 and b"CampusConnect" in resp.data)

        # 2. Student registration (2 students for peer Q&A and group join/leave)
        r_page = client.get("/register")
        csrf = extract_csrf(r_page.data)
        resp = client.post(
            "/register",
            data={
                "csrf_token": csrf,
                "roll_no": test_roll,
                "full_name": "Integration Test Student",
                "email": test_email,
                "department": "Computer Engineering",
                "semester": "4",
                "city": "Pune",
                "bio": "Automated test user",
                "password": "TestPassword123",
                "confirm_password": "TestPassword123",
            },
            follow_redirects=True,
        )
        with get_cursor() as cur:
            cur.execute("SELECT student_id, role FROM STUDENT WHERE roll_no = :1", [test_roll])
            row = cur.fetchone()
        s1_id = row[0] if row else None
        record("2. Student registration", resp.status_code == 200 and row is not None and row[1] == "STUDENT", f"student_id={s1_id}")

        # Register second student
        csrf = extract_csrf(client.get("/register").data)
        client.post(
            "/register",
            data={
                "csrf_token": csrf,
                "roll_no": test_roll2,
                "full_name": "Peer Test Student",
                "email": test_email2,
                "department": "Computer Engineering",
                "semester": "4",
                "password": "TestPassword123",
                "confirm_password": "TestPassword123",
            },
            follow_redirects=True,
        )
        with get_cursor() as cur:
            cur.execute("SELECT student_id FROM STUDENT WHERE roll_no = :1", [test_roll2])
            s2_id = cur.fetchone()[0]

        # 4. Invalid password handling
        csrf = extract_csrf(client.get("/login").data)
        resp = client.post(
            "/login",
            data={"csrf_token": csrf, "identifier": test_email, "password": "WrongPassword"},
            follow_redirects=True,
        )
        record("4. Invalid password handling", resp.status_code == 401 and b"Invalid credentials" in resp.data)

        # 3. Student login
        csrf = extract_csrf(client.get("/login").data)
        resp = client.post(
            "/login",
            data={"csrf_token": csrf, "identifier": test_email, "password": "TestPassword123"},
            follow_redirects=True,
        )
        record("3. Student login", resp.status_code == 200 and b"Student Dashboard" in resp.data)

        # 7. Role-based page protection (student tries /admin)
        resp = client.get("/admin", follow_redirects=True)
        record("7. Role-based page protection", b"Administrator access is required" in resp.data)

        # Get CS201 course_id
        with get_cursor() as cur:
            cur.execute("SELECT course_id FROM COURSE WHERE course_code = 'CS201'")
            cs201_id = cur.fetchone()[0]

        # 8. Course enrollment
        csrf = extract_csrf(client.get("/courses").data)
        resp = client.post(f"/courses/{cs201_id}/enroll", data={"csrf_token": csrf}, follow_redirects=True)
        with get_cursor() as cur:
            cur.execute("SELECT COUNT(*) FROM COURSE_ENROLLMENT WHERE student_id = :1 AND course_id = :2", [s1_id, cs201_id])
            cnt = cur.fetchone()[0]
        record("8. Course enrollment", cnt == 1 and b"Successfully enrolled" in resp.data)

        # 9. Duplicate enrollment prevention
        csrf = extract_csrf(client.get("/courses").data)
        resp = client.post(f"/courses/{cs201_id}/enroll", data={"csrf_token": csrf}, follow_redirects=True)
        record("9. Duplicate enrollment prevention", b"already enrolled" in resp.data)

        # 10. Study group creation
        csrf = extract_csrf(client.get("/groups").data)
        resp = client.post(
            "/groups",
            data={
                "csrf_token": csrf,
                "course_id": str(cs201_id),
                "group_name": "Test Integration Study Group",
                "description": "Created by integration test",
            },
            follow_redirects=True,
        )
        with get_cursor() as cur:
            cur.execute("SELECT group_id FROM STUDY_GROUP WHERE created_by = :1", [s1_id])
            gid = cur.fetchone()[0]
            cur.execute("SELECT member_role FROM GROUP_MEMBER WHERE group_id = :1 AND student_id = :2", [gid, s1_id])
            role = cur.fetchone()[0]
        record("10. Study group creation", role == "ADMIN" and b"ADMIN" in resp.data, f"group_id={gid}, role={role}")

        # 12. Resource sharing
        csrf = extract_csrf(client.get("/resources/new").data)
        resp = client.post(
            "/resources/new",
            data={
                "csrf_token": csrf,
                "course_id": str(cs201_id),
                "group_id": str(gid),
                "title": "Integration Test Resource",
                "resource_type": "NOTES",
                "resource_url": "https://example.edu/integration-notes",
                "description": "Test resource",
            },
            follow_redirects=True,
        )
        with get_cursor() as cur:
            cur.execute('SELECT resource_id FROM "RESOURCE" WHERE student_id = :1', [s1_id])
            rid = cur.fetchone()[0]
        record("12. Resource sharing", resp.status_code == 200 and b"Integration Test Resource" in resp.data, f"resource_id={rid}")

        # 13. Resource bookmarking (add & remove)
        csrf = extract_csrf(client.get(f"/resources/{rid}").data)
        client.post(f"/resources/{rid}/bookmark", data={"csrf_token": csrf}, follow_redirects=True)
        with get_cursor() as cur:
            cur.execute("SELECT COUNT(*) FROM RESOURCE_BOOKMARK WHERE resource_id = :1 AND student_id = :2", [rid, s1_id])
            bm_added = cur.fetchone()[0]
        csrf = extract_csrf(client.get("/bookmarks").data)
        client.post(f"/resources/{rid}/bookmark/remove", data={"csrf_token": csrf}, follow_redirects=True)
        with get_cursor() as cur:
            cur.execute("SELECT COUNT(*) FROM RESOURCE_BOOKMARK WHERE resource_id = :1 AND student_id = :2", [rid, s1_id])
            bm_removed = cur.fetchone()[0]
        record("13. Resource bookmarking", bm_added == 1 and bm_removed == 0)

        # 14. Question creation
        csrf = extract_csrf(client.get("/questions").data)
        resp = client.post(
            "/questions",
            data={
                "csrf_token": csrf,
                "course_id": str(cs201_id),
                "question_title": "Integration Test Question",
                "question_text": "Testing Oracle CLOB and triggers.",
            },
            follow_redirects=True,
        )
        with get_cursor() as cur:
            cur.execute("SELECT question_id FROM QUESTION WHERE student_id = :1", [s1_id])
            qid = cur.fetchone()[0]
        record("14. Question creation", resp.status_code == 200 and b"Integration Test Question" in resp.data, f"question_id={qid}")

        # 16. Self-answer prevention
        csrf = extract_csrf(client.get(f"/questions/{qid}").data)
        resp = client.post(
            f"/questions/{qid}/answers",
            data={"csrf_token": csrf, "answer_text": "Self answer attempt"},
            follow_redirects=True,
        )
        with get_cursor() as cur:
            cur.execute("SELECT COUNT(*) FROM ANSWER WHERE question_id = :1 AND student_id = :2", [qid, s1_id])
            self_cnt = cur.fetchone()[0]
        record("16. Self-answer prevention", self_cnt == 0 and b"cannot answer their own questions" in resp.data)

        # Log out s1, log in s2 for group join/leave & peer answer
        csrf = extract_csrf(client.get("/dashboard").data)
        client.post("/logout", data={"csrf_token": csrf}, follow_redirects=True)

        csrf = extract_csrf(client.get("/login").data)
        client.post("/login", data={"csrf_token": csrf, "identifier": test_email2, "password": "TestPassword123"}, follow_redirects=True)

        # Enroll s2 in CS201, join group, leave group
        csrf = extract_csrf(client.get("/courses").data)
        client.post(f"/courses/{cs201_id}/enroll", data={"csrf_token": csrf}, follow_redirects=True)

        csrf = extract_csrf(client.get(f"/groups/{gid}").data)
        client.post(f"/groups/{gid}/join", data={"csrf_token": csrf}, follow_redirects=True)
        with get_cursor() as cur:
            cur.execute("SELECT COUNT(*) FROM GROUP_MEMBER WHERE group_id = :1 AND student_id = :2", [gid, s2_id])
            joined_cnt = cur.fetchone()[0]

        csrf = extract_csrf(client.get(f"/groups/{gid}").data)
        client.post(f"/groups/{gid}/leave", data={"csrf_token": csrf}, follow_redirects=True)
        with get_cursor() as cur:
            cur.execute("SELECT COUNT(*) FROM GROUP_MEMBER WHERE group_id = :1 AND student_id = :2", [gid, s2_id])
            left_cnt = cur.fetchone()[0]
        record("11. Study group joining and leaving", joined_cnt == 1 and left_cnt == 0)

        # 15. Answer submission (peer s2 answers s1's question)
        csrf = extract_csrf(client.get(f"/questions/{qid}").data)
        resp = client.post(
            f"/questions/{qid}/answers",
            data={"csrf_token": csrf, "answer_text": "Peer answer from TEST99002."},
            follow_redirects=True,
        )
        with get_cursor() as cur:
            cur.execute("SELECT COUNT(*) FROM ANSWER WHERE question_id = :1 AND student_id = :2", [qid, s2_id])
            ans_cnt = cur.fetchone()[0]
        record("15. Answer submission", ans_cnt == 1 and b"Peer answer from TEST99002" in resp.data)

        # Log out s2
        csrf = extract_csrf(client.get("/dashboard").data)
        client.post("/logout", data={"csrf_token": csrf}, follow_redirects=True)

        # 6. Admin login (temporarily set Werkzeug hash for ADMIN001, then restore)
        with get_cursor(commit=True) as cur:
            cur.execute("SELECT password_hash FROM STUDENT WHERE roll_no = 'ADMIN001'")
            orig_admin_hash = cur.fetchone()[0]
            cur.execute(
                "UPDATE STUDENT SET password_hash = :1 WHERE roll_no = 'ADMIN001'",
                [generate_password_hash("AdminTestPass123")],
            )

        csrf = extract_csrf(client.get("/login").data)
        resp = client.post(
            "/login",
            data={"csrf_token": csrf, "identifier": "ADMIN001", "password": "AdminTestPass123"},
            follow_redirects=True,
        )
        record("6. Admin login", resp.status_code == 200 and b"Administrator Dashboard" in resp.data)

        # 17. Admin course management (create & toggle)
        csrf = extract_csrf(client.get("/admin/courses").data)
        client.post(
            "/admin/courses",
            data={
                "csrf_token": csrf,
                "action": "create",
                "course_code": test_course_code,
                "course_name": "Test Integration Course",
                "department": "Computer Engineering",
                "semester": "5",
            },
            follow_redirects=True,
        )
        with get_cursor() as cur:
            cur.execute("SELECT course_id, is_active FROM COURSE WHERE course_code = :1", [test_course_code])
            c_row = cur.fetchone()
        tc_id = c_row[0]
        csrf = extract_csrf(client.get("/admin/courses").data)
        client.post("/admin/courses", data={"csrf_token": csrf, "action": "toggle", "course_id": str(tc_id)}, follow_redirects=True)
        with get_cursor() as cur:
            cur.execute("SELECT is_active FROM COURSE WHERE course_id = :1", [tc_id])
            c_active = cur.fetchone()[0]
        record("17. Admin course management", c_row[1] == "Y" and c_active == "N")

        # 18. Student activation/deactivation (deactivate s1)
        csrf = extract_csrf(client.get("/admin/students").data)
        client.post("/admin/students", data={"csrf_token": csrf, "student_id": str(s1_id)}, follow_redirects=True)
        with get_cursor() as cur:
            cur.execute("SELECT is_active FROM STUDENT WHERE student_id = :1", [s1_id])
            s1_active = cur.fetchone()[0]
        record("18. Student activation/deactivation", s1_active == "N")

        # Log out admin
        csrf = extract_csrf(client.get("/admin").data)
        client.post("/logout", data={"csrf_token": csrf}, follow_redirects=True)

        # 5. Inactive student login rejection (s1 is now deactivated)
        csrf = extract_csrf(client.get("/login").data)
        resp = client.post(
            "/login",
            data={"csrf_token": csrf, "identifier": test_email, "password": "TestPassword123"},
            follow_redirects=True,
        )
        record("5. Inactive student login rejection", resp.status_code == 401 and b"deactivated" in resp.data)

        print("\nALL 18 INTEGRATION TESTS PASSED SUCCESSFULLY!")
    finally:
        # Restore ADMIN001 hash and clean up temporary test records
        with get_cursor(commit=True) as cur:
            if orig_admin_hash is not None:
                cur.execute("UPDATE STUDENT SET password_hash = :1 WHERE roll_no = 'ADMIN001'", [orig_admin_hash])
            cur.execute("DELETE FROM STUDENT WHERE roll_no IN (:1, :2)", [test_roll, test_roll2])
            cur.execute("DELETE FROM COURSE WHERE course_code = :1", [test_course_code])


if __name__ == "__main__":
    run_tests()
