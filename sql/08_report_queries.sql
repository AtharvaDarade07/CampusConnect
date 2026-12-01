-- ============================================================================
-- CampusConnect: Student Knowledge & Collaboration Management System
-- File: sql/08_report_queries.sql
-- Purpose: Five required analytical report queries (SRS Section 5.7).
-- Execution Order: Run after 07_sample_data.sql
-- ============================================================================

-- Report 1: Course Enrollment Report
SELECT
    c.course_id,
    c.course_code,
    c.course_name,
    c.department,
    c.semester,
    c.is_active,
    COUNT(ce.student_id) AS enrolled_students
FROM COURSE c
LEFT JOIN COURSE_ENROLLMENT ce ON ce.course_id = c.course_id
GROUP BY c.course_id, c.course_code, c.course_name, c.department, c.semester, c.is_active
ORDER BY enrolled_students DESC, c.course_code;

-- Report 2: Most Bookmarked Resources (Top 5)
SELECT
    r.resource_id,
    r.title,
    r.resource_type,
    c.course_code,
    s.full_name AS shared_by,
    COUNT(rb.student_id) AS bookmark_count
FROM "RESOURCE" r
JOIN COURSE c  ON c.course_id  = r.course_id
JOIN STUDENT s ON s.student_id = r.student_id
LEFT JOIN RESOURCE_BOOKMARK rb ON rb.resource_id = r.resource_id
GROUP BY r.resource_id, r.title, r.resource_type, c.course_code, s.full_name
ORDER BY bookmark_count DESC, r.resource_id
FETCH FIRST 5 ROWS ONLY;

-- Report 3: Unanswered Questions
SELECT
    q.question_id,
    c.course_code,
    c.course_name,
    s.full_name AS asked_by,
    q.question_title,
    q.created_at
FROM QUESTION q
JOIN COURSE c  ON c.course_id  = q.course_id
JOIN STUDENT s ON s.student_id = q.student_id
LEFT JOIN ANSWER a ON a.question_id = q.question_id
WHERE a.answer_id IS NULL
ORDER BY q.created_at DESC;

-- Report 4: Student Contribution Report
SELECT
    s.student_id,
    s.roll_no,
    s.full_name,
    s.department,
    (SELECT COUNT(*) FROM "RESOURCE" r WHERE r.student_id = s.student_id) AS resources_shared,
    (SELECT COUNT(*) FROM ANSWER a   WHERE a.student_id = s.student_id) AS answers_submitted,
    (SELECT COUNT(*) FROM QUESTION q WHERE q.student_id = s.student_id) AS questions_asked
FROM STUDENT s
WHERE s.role = 'STUDENT'
ORDER BY (
    (SELECT COUNT(*) FROM "RESOURCE" r WHERE r.student_id = s.student_id) +
    (SELECT COUNT(*) FROM ANSWER a   WHERE a.student_id = s.student_id)
) DESC, s.roll_no;

-- Report 5: Study Group Report (Groups with >= 1 member)
SELECT
    sg.group_id,
    sg.group_name,
    c.course_code,
    c.course_name,
    s.full_name AS creator_name,
    COUNT(gm.student_id) AS member_count
FROM STUDY_GROUP sg
JOIN COURSE c       ON c.course_id   = sg.course_id
JOIN STUDENT s      ON s.student_id  = sg.created_by
JOIN GROUP_MEMBER gm ON gm.group_id  = sg.group_id
GROUP BY sg.group_id, sg.group_name, c.course_code, c.course_name, s.full_name
HAVING COUNT(gm.student_id) >= 1
ORDER BY member_count DESC, sg.group_name;
