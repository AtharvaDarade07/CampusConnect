-- ============================================================================
-- CampusConnect: Student Knowledge & Collaboration Management System
-- File: sql/07_sample_data.sql
-- Purpose: Deterministic academic seed data for testing & demonstration.
-- Note: Password hashes below are placeholder demo hashes (not real passwords).
-- Execution Order: Run after 06_triggers.sql
-- ============================================================================

-- 1. Students (5 Students + 1 Admin)
INSERT INTO STUDENT (roll_no, full_name, email, password_hash, role, department, semester, city, bio)
VALUES ('VIT2025001', 'Aarav Sharma', 'aarav.sharma@vit.edu', 'DEMO_HASH_PLACEHOLDER_ONLY_1', 'STUDENT', 'Computer Engineering', 4, 'Pune', 'Focused on DBMS and backend engineering.');

INSERT INTO STUDENT (roll_no, full_name, email, password_hash, role, department, semester, city, bio)
VALUES ('VIT2025002', 'Priya Nair', 'priya.nair@vit.edu', 'DEMO_HASH_PLACEHOLDER_ONLY_2', 'STUDENT', 'Computer Engineering', 4, 'Mumbai', 'Interested in algorithms and system design.');

INSERT INTO STUDENT (roll_no, full_name, email, password_hash, role, department, semester, city, bio)
VALUES ('VIT2025003', 'Rohan Deshmukh', 'rohan.deshmukh@vit.edu', 'DEMO_HASH_PLACEHOLDER_ONLY_3', 'STUDENT', 'Information Technology', 4, 'Pune', 'Exploring computer networks and cloud labs.');

INSERT INTO STUDENT (roll_no, full_name, email, password_hash, role, department, semester, city, bio)
VALUES ('VIT2025004', 'Sneha Kulkarni', 'sneha.kulkarni@vit.edu', 'DEMO_HASH_PLACEHOLDER_ONLY_4', 'STUDENT', 'Computer Engineering', 3, 'Nashik', 'Passionate about operating systems and C.');

INSERT INTO STUDENT (roll_no, full_name, email, password_hash, role, department, semester, city, bio)
VALUES ('VIT2025005', 'Kabir Verma', 'kabir.verma@vit.edu', 'DEMO_HASH_PLACEHOLDER_ONLY_5', 'STUDENT', 'Information Technology', 4, 'Nagpur', 'Learning SQL optimization and data modeling.');

INSERT INTO STUDENT (roll_no, full_name, email, password_hash, role, department, semester, city, bio)
VALUES ('ADMIN001', 'Dr. Meera Joshi', 'admin@vit.edu', 'DEMO_HASH_PLACEHOLDER_ADMIN', 'ADMIN', 'Computer Engineering', 8, 'Pune', 'CampusConnect Portal Administrator.');

-- 2. Courses (5 active + 1 inactive for FR-17 testing)
INSERT INTO COURSE (course_code, course_name, department, semester, is_active)
VALUES ('CS201', 'Database Management Systems', 'Computer Engineering', 4, 'Y');

INSERT INTO COURSE (course_code, course_name, department, semester, is_active)
VALUES ('CS202', 'Data Structures and Algorithms', 'Computer Engineering', 3, 'Y');

INSERT INTO COURSE (course_code, course_name, department, semester, is_active)
VALUES ('CS203', 'Operating Systems', 'Computer Engineering', 4, 'Y');

INSERT INTO COURSE (course_code, course_name, department, semester, is_active)
VALUES ('IT204', 'Computer Networks', 'Information Technology', 4, 'Y');

INSERT INTO COURSE (course_code, course_name, department, semester, is_active)
VALUES ('MA201', 'Discrete Mathematics', 'Computer Engineering', 3, 'Y');

INSERT INTO COURSE (course_code, course_name, department, semester, is_active)
VALUES ('CS199', 'Legacy Elective Archive', 'Computer Engineering', 2, 'N');

-- 3. Course Enrollments & Study Groups (using stored procedures)
DECLARE
    v_s1 NUMBER; v_s2 NUMBER; v_s3 NUMBER; v_s4 NUMBER; v_s5 NUMBER;
    v_c1 NUMBER; v_c2 NUMBER; v_c3 NUMBER; v_c4 NUMBER; v_c5 NUMBER;
    v_g1 NUMBER; v_g2 NUMBER; v_g3 NUMBER;
BEGIN
    SELECT student_id INTO v_s1 FROM STUDENT WHERE roll_no = 'VIT2025001';
    SELECT student_id INTO v_s2 FROM STUDENT WHERE roll_no = 'VIT2025002';
    SELECT student_id INTO v_s3 FROM STUDENT WHERE roll_no = 'VIT2025003';
    SELECT student_id INTO v_s4 FROM STUDENT WHERE roll_no = 'VIT2025004';
    SELECT student_id INTO v_s5 FROM STUDENT WHERE roll_no = 'VIT2025005';

    SELECT course_id INTO v_c1 FROM COURSE WHERE course_code = 'CS201';
    SELECT course_id INTO v_c2 FROM COURSE WHERE course_code = 'CS202';
    SELECT course_id INTO v_c3 FROM COURSE WHERE course_code = 'CS203';
    SELECT course_id INTO v_c4 FROM COURSE WHERE course_code = 'IT204';
    SELECT course_id INTO v_c5 FROM COURSE WHERE course_code = 'MA201';

    -- Enrollments
    ENROLL_STUDENT(v_s1, v_c1);
    ENROLL_STUDENT(v_s1, v_c2);
    ENROLL_STUDENT(v_s1, v_c3);

    ENROLL_STUDENT(v_s2, v_c1);
    ENROLL_STUDENT(v_s2, v_c2);

    ENROLL_STUDENT(v_s3, v_c1);
    ENROLL_STUDENT(v_s3, v_c4);

    ENROLL_STUDENT(v_s4, v_c2);
    ENROLL_STUDENT(v_s4, v_c3);

    ENROLL_STUDENT(v_s5, v_c1);
    ENROLL_STUDENT(v_s5, v_c4);
    ENROLL_STUDENT(v_s5, v_c5);

    -- Study Groups (TRG_GROUP_CREATOR_ADMIN adds creator as ADMIN automatically)
    CREATE_STUDY_GROUP(v_c1, v_s1, 'DBMS Normalization & SQL Lab', 'Weekly practice for ER modeling, 3NF, and PL/SQL triggers.', v_g1);
    CREATE_STUDY_GROUP(v_c2, v_s2, 'DSA Graph & DP Circle', 'Problem-solving group for trees, graphs, and dynamic programming.', v_g2);
    CREATE_STUDY_GROUP(v_c4, v_s3, 'CN Subnetting & Protocols', 'Study group for TCP/IP, routing, and Wireshark labs.', v_g3);

    -- Additional Group Members
    INSERT INTO GROUP_MEMBER (group_id, student_id, member_role) VALUES (v_g1, v_s2, 'MEMBER');
    INSERT INTO GROUP_MEMBER (group_id, student_id, member_role) VALUES (v_g1, v_s3, 'MEMBER');
    INSERT INTO GROUP_MEMBER (group_id, student_id, member_role) VALUES (v_g1, v_s5, 'MEMBER');
    INSERT INTO GROUP_MEMBER (group_id, student_id, member_role) VALUES (v_g2, v_s1, 'MEMBER');
    INSERT INTO GROUP_MEMBER (group_id, student_id, member_role) VALUES (v_g2, v_s4, 'MEMBER');
    INSERT INTO GROUP_MEMBER (group_id, student_id, member_role) VALUES (v_g3, v_s5, 'MEMBER');

    -- Resources (6 resources across courses)
    INSERT INTO "RESOURCE" (course_id, student_id, group_id, title, description, resource_type, resource_url)
    VALUES (v_c1, v_s1, v_g1, 'Oracle PL/SQL Triggers Cheat Sheet', 'Concise guide to BEFORE/AFTER triggers and avoiding ORA-04091.', 'PDF', 'https://docs.oracle.com/en/database/oracle/oracle-database/21/lnpls/plsql-triggers.html');

    INSERT INTO "RESOURCE" (course_id, student_id, group_id, title, description, resource_type, resource_url)
    VALUES (v_c1, v_s2, v_g1, 'BCNF and 3NF Worked Examples', 'Step-by-step normalization decomposition notes.', 'NOTES', 'https://example.edu/dbms/normalization-notes');

    INSERT INTO "RESOURCE" (course_id, student_id, group_id, title, description, resource_type, resource_url)
    VALUES (v_c2, v_s2, v_g2, 'Dijkstra and Bellman-Ford Lecture Slides', 'Visual walkthrough of shortest-path algorithms.', 'SLIDES', 'https://example.edu/dsa/shortest-paths-slides');

    INSERT INTO "RESOURCE" (course_id, student_id, group_id, title, description, resource_type, resource_url)
    VALUES (v_c3, v_s4, NULL, 'CPU Scheduling & Deadlock Video', '45-minute lecture covering Banker algorithm and MLFQ.', 'VIDEO', 'https://example.edu/os/scheduling-video');

    INSERT INTO "RESOURCE" (course_id, student_id, group_id, title, description, resource_type, resource_url)
    VALUES (v_c4, v_s3, v_g3, 'IPv4 Subnetting Practice Tutorial', 'Interactive CIDR and subnet mask exercises.', 'TUTORIAL', 'https://example.edu/cn/subnetting-tutorial');

    INSERT INTO "RESOURCE" (course_id, student_id, group_id, title, description, resource_type, resource_url)
    VALUES (v_c5, v_s5, NULL, 'Graph Theory & Recurrence Relations', 'Reference link for discrete math proofs.', 'LINK', 'https://example.edu/math/discrete-graphs');

    -- Questions (4 questions: 2 answered, 2 unanswered)
    INSERT INTO QUESTION (course_id, student_id, question_title, question_text)
    VALUES (v_c1, v_s1, 'Why does ORA-04091 mutating table error happen?', 'When I query the same table inside a FOR EACH ROW trigger, Oracle throws ORA-04091. How should we structure triggers instead?');

    INSERT INTO QUESTION (course_id, student_id, question_title, question_text)
    VALUES (v_c1, v_s3, 'Difference between 3NF and BCNF?', 'Can someone explain with a functional dependency example when a 3NF relation is not in BCNF?');

    INSERT INTO QUESTION (course_id, student_id, question_title, question_text)
    VALUES (v_c2, v_s4, 'Time complexity of Kahn topological sort?', 'How is O(V + E) derived when using an adjacency list and in-degree array?');

    INSERT INTO QUESTION (course_id, student_id, question_title, question_text)
    VALUES (v_c4, v_s5, 'TCP 3-way handshake vs 4-way teardown', 'Why does connection termination require four segments instead of three?');
END;
/

-- 4. Answers & Bookmarks
DECLARE
    v_s1 NUMBER; v_s2 NUMBER; v_s3 NUMBER; v_s4 NUMBER; v_s5 NUMBER;
    v_q1 NUMBER; v_q2 NUMBER;
    v_r1 NUMBER; v_r2 NUMBER; v_r3 NUMBER; v_r4 NUMBER; v_r5 NUMBER; v_r6 NUMBER;
BEGIN
    SELECT student_id INTO v_s1 FROM STUDENT WHERE roll_no = 'VIT2025001';
    SELECT student_id INTO v_s2 FROM STUDENT WHERE roll_no = 'VIT2025002';
    SELECT student_id INTO v_s3 FROM STUDENT WHERE roll_no = 'VIT2025003';
    SELECT student_id INTO v_s4 FROM STUDENT WHERE roll_no = 'VIT2025004';
    SELECT student_id INTO v_s5 FROM STUDENT WHERE roll_no = 'VIT2025005';

    SELECT question_id INTO v_q1 FROM QUESTION WHERE question_title LIKE 'Why does ORA-04091%';
    SELECT question_id INTO v_q2 FROM QUESTION WHERE question_title LIKE 'Difference between 3NF%';

    -- Answers (answered by other students, not the question author)
    INSERT INTO ANSWER (question_id, student_id, answer_text)
    VALUES (v_q1, v_s2, 'Oracle blocks reading a table while a row-level trigger is modifying it. Use a COMPOUND TRIGGER or enforce cross-row checks in a PL/SQL procedure.');

    INSERT INTO ANSWER (question_id, student_id, answer_text)
    VALUES (v_q1, v_s5, 'You can also validate parent tables (like COURSE_ENROLLMENT) from a child table trigger safely because the parent table is not mutating.');

    INSERT INTO ANSWER (question_id, student_id, answer_text)
    VALUES (v_q2, v_s1, 'In 3NF, a non-prime attribute cannot depend transitively on a candidate key, whereas BCNF requires every determinant to be a superkey.');

    -- Bookmarks
    SELECT resource_id INTO v_r1 FROM "RESOURCE" WHERE title LIKE 'Oracle PL/SQL Triggers%';
    SELECT resource_id INTO v_r2 FROM "RESOURCE" WHERE title LIKE 'BCNF and 3NF%';
    SELECT resource_id INTO v_r3 FROM "RESOURCE" WHERE title LIKE 'Dijkstra%';
    SELECT resource_id INTO v_r4 FROM "RESOURCE" WHERE title LIKE 'CPU Scheduling%';
    SELECT resource_id INTO v_r5 FROM "RESOURCE" WHERE title LIKE 'IPv4 Subnetting%';
    SELECT resource_id INTO v_r6 FROM "RESOURCE" WHERE title LIKE 'Graph Theory%';

    INSERT INTO RESOURCE_BOOKMARK (resource_id, student_id) VALUES (v_r1, v_s2);
    INSERT INTO RESOURCE_BOOKMARK (resource_id, student_id) VALUES (v_r1, v_s3);
    INSERT INTO RESOURCE_BOOKMARK (resource_id, student_id) VALUES (v_r1, v_s4);
    INSERT INTO RESOURCE_BOOKMARK (resource_id, student_id) VALUES (v_r1, v_s5);
    INSERT INTO RESOURCE_BOOKMARK (resource_id, student_id) VALUES (v_r2, v_s1);
    INSERT INTO RESOURCE_BOOKMARK (resource_id, student_id) VALUES (v_r2, v_s3);
    INSERT INTO RESOURCE_BOOKMARK (resource_id, student_id) VALUES (v_r2, v_s5);
    INSERT INTO RESOURCE_BOOKMARK (resource_id, student_id) VALUES (v_r3, v_s1);
    INSERT INTO RESOURCE_BOOKMARK (resource_id, student_id) VALUES (v_r3, v_s4);
    INSERT INTO RESOURCE_BOOKMARK (resource_id, student_id) VALUES (v_r4, v_s1);
    INSERT INTO RESOURCE_BOOKMARK (resource_id, student_id) VALUES (v_r5, v_s5);
    INSERT INTO RESOURCE_BOOKMARK (resource_id, student_id) VALUES (v_r6, v_s2);
END;
/

COMMIT;
