-- ============================================================================
-- CampusConnect: Student Knowledge & Collaboration Management System
-- File: sql/06_triggers.sql
-- Purpose: Enforce business rules BR-03, BR-04, BR-07, BR-08, BR-10, BR-11.
--          Designed to avoid ORA-04091 mutating-table errors.
-- Execution Order: Run after 05_functions.sql
-- ============================================================================

-- 1. BR-07: Group creator is automatically inserted into GROUP_MEMBER as ADMIN.
--    Uses a COMPOUND TRIGGER so GROUP_MEMBER's trigger can query STUDY_GROUP
--    in AFTER STATEMENT without ORA-04091 mutating-table error.
CREATE OR REPLACE TRIGGER TRG_GROUP_CREATOR_ADMIN
FOR INSERT ON STUDY_GROUP
COMPOUND TRIGGER
    TYPE t_group_rec IS RECORD (
        group_id   STUDY_GROUP.group_id%TYPE,
        created_by STUDY_GROUP.created_by%TYPE
    );
    TYPE t_group_list IS TABLE OF t_group_rec INDEX BY PLS_INTEGER;
    g_new_groups t_group_list;

    AFTER EACH ROW IS
        v_idx PLS_INTEGER := g_new_groups.COUNT + 1;
    BEGIN
        g_new_groups(v_idx).group_id   := :NEW.group_id;
        g_new_groups(v_idx).created_by := :NEW.created_by;
    END AFTER EACH ROW;

    AFTER STATEMENT IS
    BEGIN
        FOR i IN 1 .. g_new_groups.COUNT LOOP
            INSERT INTO GROUP_MEMBER (group_id, student_id, member_role)
            VALUES (g_new_groups(i).group_id, g_new_groups(i).created_by, 'ADMIN');
        END LOOP;
        g_new_groups.DELETE;
    END AFTER STATEMENT;
END TRG_GROUP_CREATOR_ADMIN;
/

-- 2. BR-08: Student must be enrolled in the group's course to join that group
CREATE OR REPLACE TRIGGER TRG_CHECK_GROUP_MEMBER_ENROLL
BEFORE INSERT OR UPDATE ON GROUP_MEMBER
FOR EACH ROW
DECLARE
    v_course_id NUMBER;
    v_enrolled  NUMBER;
BEGIN
    SELECT course_id
      INTO v_course_id
      FROM STUDY_GROUP
     WHERE group_id = :NEW.group_id;

    SELECT COUNT(*)
      INTO v_enrolled
      FROM COURSE_ENROLLMENT
     WHERE student_id = :NEW.student_id
       AND course_id  = v_course_id;

    IF v_enrolled = 0 THEN
        RAISE_APPLICATION_ERROR(-20002, 'Student must be enrolled in the course to join its study group.');
    END IF;
END;
/

-- 3. BR-03 & BR-11: Enrolled before sharing resource; group_id must match course_id
CREATE OR REPLACE TRIGGER TRG_CHECK_RESOURCE_RULES
BEFORE INSERT OR UPDATE ON "RESOURCE"
FOR EACH ROW
DECLARE
    v_enrolled        NUMBER;
    v_group_course_id NUMBER;
BEGIN
    SELECT COUNT(*)
      INTO v_enrolled
      FROM COURSE_ENROLLMENT
     WHERE student_id = :NEW.student_id
       AND course_id  = :NEW.course_id;

    IF v_enrolled = 0 THEN
        RAISE_APPLICATION_ERROR(-20003, 'Student must be enrolled in the course before sharing a resource.');
    END IF;

    IF :NEW.group_id IS NOT NULL THEN
        SELECT course_id
          INTO v_group_course_id
          FROM STUDY_GROUP
         WHERE group_id = :NEW.group_id;

        IF v_group_course_id <> :NEW.course_id THEN
            RAISE_APPLICATION_ERROR(-20004, 'Study group does not belong to the selected resource course.');
        END IF;
    END IF;
END;
/

-- 4. BR-04: Student must be enrolled in the course before asking a question
CREATE OR REPLACE TRIGGER TRG_CHECK_QUESTION_ENROLL
BEFORE INSERT OR UPDATE ON QUESTION
FOR EACH ROW
DECLARE
    v_enrolled NUMBER;
BEGIN
    SELECT COUNT(*)
      INTO v_enrolled
      FROM COURSE_ENROLLMENT
     WHERE student_id = :NEW.student_id
       AND course_id  = :NEW.course_id;

    IF v_enrolled = 0 THEN
        RAISE_APPLICATION_ERROR(-20005, 'Student must be enrolled in the course before asking a question.');
    END IF;
END;
/

-- 5. BR-10: Student cannot answer their own question
CREATE OR REPLACE TRIGGER TRG_CHECK_NO_SELF_ANSWER
BEFORE INSERT OR UPDATE ON ANSWER
FOR EACH ROW
DECLARE
    v_question_author NUMBER;
BEGIN
    SELECT student_id
      INTO v_question_author
      FROM QUESTION
     WHERE question_id = :NEW.question_id;

    IF v_question_author = :NEW.student_id THEN
        RAISE_APPLICATION_ERROR(-20007, 'Students cannot answer their own questions.');
    END IF;
END;
/
