-- ============================================================================
-- CampusConnect: Student Knowledge & Collaboration Management System
-- File: sql/04_procedures.sql
-- Purpose: PL/SQL stored procedures (SRS Section 4.5 & group leave rule).
-- Execution Order: Run after 03_create_views.sql
-- ============================================================================

-- 1. ENROLL_STUDENT: Validates active student/course & enrolls student
CREATE OR REPLACE PROCEDURE ENROLL_STUDENT (
    p_student_id IN NUMBER,
    p_course_id  IN NUMBER
) AS
    v_student_active CHAR(1);
    v_course_active  CHAR(1);
BEGIN
    SELECT is_active
      INTO v_student_active
      FROM STUDENT
     WHERE student_id = p_student_id;

    IF v_student_active <> 'Y' THEN
        RAISE_APPLICATION_ERROR(-20010, 'Inactive student accounts cannot enroll in courses.');
    END IF;

    SELECT is_active
      INTO v_course_active
      FROM COURSE
     WHERE course_id = p_course_id;

    IF v_course_active <> 'Y' THEN
        RAISE_APPLICATION_ERROR(-20011, 'Cannot enroll in an inactive course.');
    END IF;

    INSERT INTO COURSE_ENROLLMENT (student_id, course_id)
    VALUES (p_student_id, p_course_id);
EXCEPTION
    WHEN NO_DATA_FOUND THEN
        RAISE_APPLICATION_ERROR(-20012, 'Invalid student_id or course_id.');
    WHEN DUP_VAL_ON_INDEX THEN
        RAISE_APPLICATION_ERROR(-20001, 'Student is already enrolled in this course.');
END ENROLL_STUDENT;
/

-- 2. CREATE_STUDY_GROUP: Validates enrollment, creates group, returns group_id.
--    Note: TRG_GROUP_CREATOR_ADMIN automatically adds creator as ADMIN.
CREATE OR REPLACE PROCEDURE CREATE_STUDY_GROUP (
    p_course_id   IN  NUMBER,
    p_student_id  IN  NUMBER,
    p_group_name  IN  VARCHAR2,
    p_description IN  VARCHAR2,
    p_group_id    OUT NUMBER
) AS
    v_enrolled NUMBER;
BEGIN
    SELECT COUNT(*)
      INTO v_enrolled
      FROM COURSE_ENROLLMENT
     WHERE student_id = p_student_id
       AND course_id  = p_course_id;

    IF v_enrolled = 0 THEN
        RAISE_APPLICATION_ERROR(-20002, 'Student must be enrolled in the course to create a study group.');
    END IF;

    INSERT INTO STUDY_GROUP (course_id, group_name, description, created_by)
    VALUES (p_course_id, TRIM(p_group_name), TRIM(p_description), p_student_id)
    RETURNING group_id INTO p_group_id;
END CREATE_STUDY_GROUP;
/

-- 3. LEAVE_STUDY_GROUP: Allows member to leave while preventing sole ADMIN abandonment.
CREATE OR REPLACE PROCEDURE LEAVE_STUDY_GROUP (
    p_group_id   IN NUMBER,
    p_student_id IN NUMBER
) AS
    v_role         VARCHAR2(20);
    v_other_admins NUMBER;
    v_other_mems   NUMBER;
BEGIN
    SELECT member_role
      INTO v_role
      FROM GROUP_MEMBER
     WHERE group_id   = p_group_id
       AND student_id = p_student_id;

    IF v_role = 'ADMIN' THEN
        SELECT COUNT(*)
          INTO v_other_admins
          FROM GROUP_MEMBER
         WHERE group_id    = p_group_id
           AND student_id <> p_student_id
           AND member_role = 'ADMIN';

        SELECT COUNT(*)
          INTO v_other_mems
          FROM GROUP_MEMBER
         WHERE group_id    = p_group_id
           AND student_id <> p_student_id;

        IF v_other_admins = 0 AND v_other_mems > 0 THEN
            RAISE_APPLICATION_ERROR(-20006, 'Sole group ADMIN cannot leave while other members remain.');
        END IF;
    END IF;

    DELETE FROM GROUP_MEMBER
     WHERE group_id   = p_group_id
       AND student_id = p_student_id;
EXCEPTION
    WHEN NO_DATA_FOUND THEN
        RAISE_APPLICATION_ERROR(-20013, 'Student is not a member of this study group.');
END LEAVE_STUDY_GROUP;
/
