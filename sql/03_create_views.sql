-- ============================================================================
-- CampusConnect: Student Knowledge & Collaboration Management System
-- File: sql/03_create_views.sql
-- Purpose: Reporting & dashboard views (SRS Section 4.5).
-- Execution Order: Run after 02_constraints_indexes.sql
-- ============================================================================

-- 1. V_COURSE_RESOURCE_STATS: Course-level enrollment, resource, group & Q&A counts
CREATE OR REPLACE VIEW V_COURSE_RESOURCE_STATS AS
SELECT
    c.course_id,
    c.course_code,
    c.course_name,
    c.department,
    c.semester,
    c.is_active,
    (SELECT COUNT(*) FROM COURSE_ENROLLMENT ce WHERE ce.course_id = c.course_id) AS enrollment_count,
    (SELECT COUNT(*) FROM STUDY_GROUP sg       WHERE sg.course_id = c.course_id) AS study_group_count,
    (SELECT COUNT(*) FROM "RESOURCE" r         WHERE r.course_id  = c.course_id) AS resource_count,
    (SELECT COUNT(*) FROM QUESTION q           WHERE q.course_id  = c.course_id) AS question_count
FROM COURSE c;

-- 2. V_QUESTION_ANSWER_STATS: Question details with author, course & answer count
CREATE OR REPLACE VIEW V_QUESTION_ANSWER_STATS AS
SELECT
    q.question_id,
    q.course_id,
    c.course_code,
    c.course_name,
    q.student_id AS author_id,
    s.full_name  AS author_name,
    q.question_title,
    q.created_at,
    COUNT(a.answer_id) AS answer_count,
    CASE WHEN COUNT(a.answer_id) = 0 THEN 'N' ELSE 'Y' END AS is_answered
FROM QUESTION q
JOIN COURSE c  ON c.course_id  = q.course_id
JOIN STUDENT s ON s.student_id = q.student_id
LEFT JOIN ANSWER a ON a.question_id = q.question_id
GROUP BY
    q.question_id,
    q.course_id,
    c.course_code,
    c.course_name,
    q.student_id,
    s.full_name,
    q.question_title,
    q.created_at;

-- 3. V_STUDENT_ACTIVITY_SUMMARY: Per-student academic collaboration summary
CREATE OR REPLACE VIEW V_STUDENT_ACTIVITY_SUMMARY AS
SELECT
    s.student_id,
    s.roll_no,
    s.full_name,
    s.email,
    s.role,
    s.department,
    s.semester,
    s.is_active,
    (SELECT COUNT(*) FROM COURSE_ENROLLMENT ce WHERE ce.student_id = s.student_id) AS enrolled_courses_count,
    (SELECT COUNT(*) FROM GROUP_MEMBER gm      WHERE gm.student_id = s.student_id) AS groups_joined_count,
    (SELECT COUNT(*) FROM "RESOURCE" r         WHERE r.student_id  = s.student_id) AS resources_shared_count,
    (SELECT COUNT(*) FROM QUESTION q           WHERE q.student_id  = s.student_id) AS questions_asked_count,
    (SELECT COUNT(*) FROM ANSWER a             WHERE a.student_id  = s.student_id) AS answers_submitted_count,
    (SELECT COUNT(*) FROM RESOURCE_BOOKMARK rb WHERE rb.student_id = s.student_id) AS bookmarks_count
FROM STUDENT s;
