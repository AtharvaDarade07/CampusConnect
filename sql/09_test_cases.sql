-- ============================================================================
-- CampusConnect: Student Knowledge & Collaboration Management System
-- File: sql/09_test_cases.sql
-- Purpose: Database test cases TC-01 through TC-10 (SRS Section 6.1).
-- Execution Order: Run after 07_sample_data.sql (with SERVEROUTPUT ON)
-- ============================================================================

SET SERVEROUTPUT ON;

DECLARE
    v_s1 NUMBER; v_s4 NUMBER;
    v_c1 NUMBER; v_c4 NUMBER;
    v_g1 NUMBER; v_g3 NUMBER;
    v_r1 NUMBER; v_q1 NUMBER;
    v_role VARCHAR2(20);
    v_tmp  NUMBER;
BEGIN
    SELECT student_id INTO v_s1 FROM STUDENT WHERE roll_no = 'VIT2025001';
    SELECT student_id INTO v_s4 FROM STUDENT WHERE roll_no = 'VIT2025004';
    SELECT course_id  INTO v_c1 FROM COURSE  WHERE course_code = 'CS201';
    SELECT course_id  INTO v_c4 FROM COURSE  WHERE course_code = 'IT204';
    SELECT group_id   INTO v_g1 FROM STUDY_GROUP WHERE group_name LIKE 'DBMS Normalization%';
    SELECT group_id   INTO v_g3 FROM STUDY_GROUP WHERE group_name LIKE 'CN Subnetting%';
    SELECT resource_id INTO v_r1 FROM "RESOURCE" WHERE title LIKE 'Oracle PL/SQL Triggers%';
    SELECT question_id INTO v_q1 FROM QUESTION WHERE question_title LIKE 'Why does ORA-04091%';

    -- TC-01: Duplicate roll_no or email rejected by UNIQUE constraint
    BEGIN
        INSERT INTO STUDENT (roll_no, full_name, email, password_hash, role, department, semester)
        VALUES ('VIT2025001', 'Dup User', 'dup@vit.edu', 'HASH', 'STUDENT', 'Computer Engineering', 4);
        DBMS_OUTPUT.PUT_LINE('TC-01: FAIL (duplicate roll_no allowed)');
        ROLLBACK;
    EXCEPTION
        WHEN DUP_VAL_ON_INDEX THEN
            DBMS_OUTPUT.PUT_LINE('TC-01: PASS (duplicate roll_no/email rejected by UNIQUE constraint)');
    END;

    -- TC-02: Duplicate course enrollment rejected by composite PK
    BEGIN
        INSERT INTO COURSE_ENROLLMENT (student_id, course_id) VALUES (v_s1, v_c1);
        DBMS_OUTPUT.PUT_LINE('TC-02: FAIL (duplicate enrollment allowed)');
        ROLLBACK;
    EXCEPTION
        WHEN DUP_VAL_ON_INDEX THEN
            DBMS_OUTPUT.PUT_LINE('TC-02: PASS (duplicate enrollment rejected by PK_COURSE_ENROLLMENT)');
    END;

    -- TC-03: Join a study group without enrollment in its course (v_s4 not in IT204)
    BEGIN
        INSERT INTO GROUP_MEMBER (group_id, student_id, member_role) VALUES (v_g3, v_s4, 'MEMBER');
        DBMS_OUTPUT.PUT_LINE('TC-03: FAIL (unenrolled student joined group)');
        ROLLBACK;
    EXCEPTION
        WHEN OTHERS THEN
            DBMS_OUTPUT.PUT_LINE('TC-03: PASS (' || SQLERRM || ')');
    END;

    -- TC-04: Group creator automatically added as ADMIN
    SELECT member_role INTO v_role
      FROM GROUP_MEMBER
     WHERE group_id = v_g1 AND student_id = v_s1;
    IF v_role = 'ADMIN' THEN
        DBMS_OUTPUT.PUT_LINE('TC-04: PASS (group creator role is ADMIN)');
    ELSE
        DBMS_OUTPUT.PUT_LINE('TC-04: FAIL (expected ADMIN, got ' || v_role || ')');
    END IF;

    -- TC-05: Share resource for course without enrollment (v_s4 not in CS201)
    BEGIN
        INSERT INTO "RESOURCE" (course_id, student_id, title, resource_type, resource_url)
        VALUES (v_c1, v_s4, 'Unauthorized Resource', 'PDF', 'https://example.edu/test.pdf');
        DBMS_OUTPUT.PUT_LINE('TC-05: FAIL (unenrolled student shared resource)');
        ROLLBACK;
    EXCEPTION
        WHEN OTHERS THEN
            DBMS_OUTPUT.PUT_LINE('TC-05: PASS (' || SQLERRM || ')');
    END;

    -- TC-06: Attach resource to a group from another course (course CS201, group from IT204)
    BEGIN
        INSERT INTO "RESOURCE" (course_id, student_id, group_id, title, resource_type, resource_url)
        VALUES (v_c1, v_s1, v_g3, 'Mismatched Group Resource', 'LINK', 'https://example.edu/mismatch');
        DBMS_OUTPUT.PUT_LINE('TC-06: FAIL (mismatched group/course allowed)');
        ROLLBACK;
    EXCEPTION
        WHEN OTHERS THEN
            DBMS_OUTPUT.PUT_LINE('TC-06: PASS (' || SQLERRM || ')');
    END;

    -- TC-07: Ask question in course without enrollment (v_s4 not in CS201)
    BEGIN
        INSERT INTO QUESTION (course_id, student_id, question_title, question_text)
        VALUES (v_c1, v_s4, 'Unauthorized Question', 'Should fail trigger.');
        DBMS_OUTPUT.PUT_LINE('TC-07: FAIL (unenrolled student asked question)');
        ROLLBACK;
    EXCEPTION
        WHEN OTHERS THEN
            DBMS_OUTPUT.PUT_LINE('TC-07: PASS (' || SQLERRM || ')');
    END;

    -- TC-08: Answer own question (v_s1 authored v_q1)
    BEGIN
        INSERT INTO ANSWER (question_id, student_id, answer_text)
        VALUES (v_q1, v_s1, 'Self answer attempt.');
        DBMS_OUTPUT.PUT_LINE('TC-08: FAIL (self-answer allowed)');
        ROLLBACK;
    EXCEPTION
        WHEN OTHERS THEN
            DBMS_OUTPUT.PUT_LINE('TC-08: PASS (' || SQLERRM || ')');
    END;

    -- TC-09: Bookmark same resource twice (v_s2 already bookmarked v_r1)
    BEGIN
        INSERT INTO RESOURCE_BOOKMARK (resource_id, student_id) VALUES (v_r1, v_s1);
        INSERT INTO RESOURCE_BOOKMARK (resource_id, student_id) VALUES (v_r1, v_s1);
        DBMS_OUTPUT.PUT_LINE('TC-09: FAIL (duplicate bookmark allowed)');
        ROLLBACK;
    EXCEPTION
        WHEN DUP_VAL_ON_INDEX THEN
            DBMS_OUTPUT.PUT_LINE('TC-09: PASS (duplicate bookmark rejected by PK_RESOURCE_BOOKMARK)');
            ROLLBACK;
    END;

    -- TC-10: Delete a student inside a savepoint and verify ON DELETE CASCADE
    SAVEPOINT sp_tc10;
    DELETE FROM STUDENT WHERE student_id = v_s4;
    SELECT COUNT(*) INTO v_tmp FROM COURSE_ENROLLMENT WHERE student_id = v_s4;
    IF v_tmp = 0 THEN
        DBMS_OUTPUT.PUT_LINE('TC-10: PASS (ON DELETE CASCADE removed dependent enrollments; rolled back to preserve seed)');
    ELSE
        DBMS_OUTPUT.PUT_LINE('TC-10: FAIL (dependent rows still present)');
    END IF;
    ROLLBACK TO sp_tc10;
END;
/
