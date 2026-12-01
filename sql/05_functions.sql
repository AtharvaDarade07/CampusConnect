-- ============================================================================
-- CampusConnect: Student Knowledge & Collaboration Management System
-- File: sql/05_functions.sql
-- Purpose: PL/SQL stored functions (SRS Section 4.5).
-- Execution Order: Run after 04_procedures.sql
-- ============================================================================

-- 1. RESOURCE_COUNT_FOR_COURSE: Returns total resources shared in a course
CREATE OR REPLACE FUNCTION RESOURCE_COUNT_FOR_COURSE (
    p_course_id IN NUMBER
) RETURN NUMBER AS
    v_count NUMBER;
BEGIN
    SELECT COUNT(*)
      INTO v_count
      FROM "RESOURCE"
     WHERE course_id = p_course_id;

    RETURN v_count;
END RESOURCE_COUNT_FOR_COURSE;
/

-- 2. IS_STUDENT_ENROLLED: Returns 'Y' if enrolled, 'N' otherwise
CREATE OR REPLACE FUNCTION IS_STUDENT_ENROLLED (
    p_student_id IN NUMBER,
    p_course_id  IN NUMBER
) RETURN CHAR AS
    v_count NUMBER;
BEGIN
    SELECT COUNT(*)
      INTO v_count
      FROM COURSE_ENROLLMENT
     WHERE student_id = p_student_id
       AND course_id  = p_course_id;

    IF v_count > 0 THEN
        RETURN 'Y';
    ELSE
        RETURN 'N';
    END IF;
END IS_STUDENT_ENROLLED;
/
