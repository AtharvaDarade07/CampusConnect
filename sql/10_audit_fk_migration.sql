-- ============================================================================
-- CampusConnect: Safe Foreign Key Deletion-Policy Migration Script
-- File: sql/10_audit_fk_migration.sql
-- Purpose: Replace ON DELETE CASCADE with Oracle default NO ACTION (RESTRICT)
--          on historical academic records & creator references so STUDENT/COURSE
--          soft-deactivation (is_active = 'N') is enforced and historical
--          STUDY_GROUP, RESOURCE, QUESTION, and ANSWER rows are protected.
-- Impact:  Zero data loss; only alters FK metadata. Existing rows remain intact.
-- NOTE:    Execute ONLY after Part A audit approval.
-- ============================================================================

-- 1. Protect STUDY_GROUP from accidental COURSE or creator STUDENT deletion
ALTER TABLE STUDY_GROUP DROP CONSTRAINT FK_SG_COURSE;
ALTER TABLE STUDY_GROUP
    ADD CONSTRAINT FK_SG_COURSE
    FOREIGN KEY (course_id) REFERENCES COURSE(course_id);

ALTER TABLE STUDY_GROUP DROP CONSTRAINT FK_SG_CREATOR;
ALTER TABLE STUDY_GROUP
    ADD CONSTRAINT FK_SG_CREATOR
    FOREIGN KEY (created_by) REFERENCES STUDENT(student_id);

-- 2. Protect historical RESOURCE records (keep FK_RES_GROUP as ON DELETE SET NULL)
ALTER TABLE "RESOURCE" DROP CONSTRAINT FK_RES_COURSE;
ALTER TABLE "RESOURCE"
    ADD CONSTRAINT FK_RES_COURSE
    FOREIGN KEY (course_id) REFERENCES COURSE(course_id);

ALTER TABLE "RESOURCE" DROP CONSTRAINT FK_RES_STUDENT;
ALTER TABLE "RESOURCE"
    ADD CONSTRAINT FK_RES_STUDENT
    FOREIGN KEY (student_id) REFERENCES STUDENT(student_id);

-- 3. Protect historical QUESTION records
ALTER TABLE QUESTION DROP CONSTRAINT FK_Q_COURSE;
ALTER TABLE QUESTION
    ADD CONSTRAINT FK_Q_COURSE
    FOREIGN KEY (course_id) REFERENCES COURSE(course_id);

ALTER TABLE QUESTION DROP CONSTRAINT FK_Q_STUDENT;
ALTER TABLE QUESTION
    ADD CONSTRAINT FK_Q_STUDENT
    FOREIGN KEY (student_id) REFERENCES STUDENT(student_id);

-- 4. Protect historical ANSWER records from student deletion
ALTER TABLE ANSWER DROP CONSTRAINT FK_ANS_STUDENT;
ALTER TABLE ANSWER
    ADD CONSTRAINT FK_ANS_STUDENT
    FOREIGN KEY (student_id) REFERENCES STUDENT(student_id);
