-- ============================================================================
-- CampusConnect: Student Knowledge & Collaboration Management System
-- File: sql/02_constraints_indexes.sql
-- Purpose: Composite PKs, UNIQUE, CHECK, FOREIGN KEY constraints & Indexes.
-- Execution Order: Run after 01_create_tables.sql
-- ============================================================================

-- ----------------------------------------------------------------------------
-- 1. Composite Primary Keys for Associative Tables
-- ----------------------------------------------------------------------------
ALTER TABLE COURSE_ENROLLMENT
    ADD CONSTRAINT PK_COURSE_ENROLLMENT PRIMARY KEY (student_id, course_id);

ALTER TABLE GROUP_MEMBER
    ADD CONSTRAINT PK_GROUP_MEMBER PRIMARY KEY (group_id, student_id);

ALTER TABLE RESOURCE_BOOKMARK
    ADD CONSTRAINT PK_RESOURCE_BOOKMARK PRIMARY KEY (resource_id, student_id);

-- ----------------------------------------------------------------------------
-- 2. Unique Constraints (BR-01 & Course Code)
-- ----------------------------------------------------------------------------
ALTER TABLE STUDENT
    ADD CONSTRAINT UQ_STUDENT_ROLL_NO UNIQUE (roll_no);

ALTER TABLE STUDENT
    ADD CONSTRAINT UQ_STUDENT_EMAIL UNIQUE (email);

ALTER TABLE COURSE
    ADD CONSTRAINT UQ_COURSE_CODE UNIQUE (course_code);

-- ----------------------------------------------------------------------------
-- 3. Check Constraints
-- ----------------------------------------------------------------------------
ALTER TABLE STUDENT
    ADD CONSTRAINT CHK_STUDENT_ROLE CHECK (role IN ('STUDENT', 'ADMIN'));

ALTER TABLE STUDENT
    ADD CONSTRAINT CHK_STUDENT_SEMESTER CHECK (semester BETWEEN 1 AND 8);

ALTER TABLE STUDENT
    ADD CONSTRAINT CHK_STUDENT_ACTIVE CHECK (is_active IN ('Y', 'N'));

ALTER TABLE COURSE
    ADD CONSTRAINT CHK_COURSE_SEMESTER CHECK (semester BETWEEN 1 AND 8);

ALTER TABLE COURSE
    ADD CONSTRAINT CHK_COURSE_ACTIVE CHECK (is_active IN ('Y', 'N'));

ALTER TABLE GROUP_MEMBER
    ADD CONSTRAINT CHK_GROUP_MEMBER_ROLE CHECK (member_role IN ('ADMIN', 'MEMBER'));

ALTER TABLE "RESOURCE"
    ADD CONSTRAINT CHK_RESOURCE_TYPE CHECK (
        resource_type IN ('NOTES', 'PDF', 'VIDEO', 'TUTORIAL', 'SLIDES', 'LINK')
    );

ALTER TABLE "RESOURCE"
    ADD CONSTRAINT CHK_RESOURCE_URL CHECK (
        REGEXP_LIKE(resource_url, '^https?://', 'i')
    );

-- ----------------------------------------------------------------------------
-- 4. Foreign Key Constraints & Documented ON DELETE Behaviour
-- ----------------------------------------------------------------------------
-- COURSE_ENROLLMENT
ALTER TABLE COURSE_ENROLLMENT
    ADD CONSTRAINT FK_CE_STUDENT
    FOREIGN KEY (student_id) REFERENCES STUDENT(student_id) ON DELETE CASCADE;

ALTER TABLE COURSE_ENROLLMENT
    ADD CONSTRAINT FK_CE_COURSE
    FOREIGN KEY (course_id) REFERENCES COURSE(course_id) ON DELETE CASCADE;

-- STUDY_GROUP
ALTER TABLE STUDY_GROUP
    ADD CONSTRAINT FK_SG_COURSE
    FOREIGN KEY (course_id) REFERENCES COURSE(course_id) ON DELETE CASCADE;

ALTER TABLE STUDY_GROUP
    ADD CONSTRAINT FK_SG_CREATOR
    FOREIGN KEY (created_by) REFERENCES STUDENT(student_id) ON DELETE CASCADE;

-- GROUP_MEMBER
ALTER TABLE GROUP_MEMBER
    ADD CONSTRAINT FK_GM_GROUP
    FOREIGN KEY (group_id) REFERENCES STUDY_GROUP(group_id) ON DELETE CASCADE;

ALTER TABLE GROUP_MEMBER
    ADD CONSTRAINT FK_GM_STUDENT
    FOREIGN KEY (student_id) REFERENCES STUDENT(student_id) ON DELETE CASCADE;

-- RESOURCE
ALTER TABLE "RESOURCE"
    ADD CONSTRAINT FK_RES_COURSE
    FOREIGN KEY (course_id) REFERENCES COURSE(course_id) ON DELETE CASCADE;

ALTER TABLE "RESOURCE"
    ADD CONSTRAINT FK_RES_STUDENT
    FOREIGN KEY (student_id) REFERENCES STUDENT(student_id) ON DELETE CASCADE;

ALTER TABLE "RESOURCE"
    ADD CONSTRAINT FK_RES_GROUP
    FOREIGN KEY (group_id) REFERENCES STUDY_GROUP(group_id) ON DELETE SET NULL;

-- QUESTION
ALTER TABLE QUESTION
    ADD CONSTRAINT FK_Q_COURSE
    FOREIGN KEY (course_id) REFERENCES COURSE(course_id) ON DELETE CASCADE;

ALTER TABLE QUESTION
    ADD CONSTRAINT FK_Q_STUDENT
    FOREIGN KEY (student_id) REFERENCES STUDENT(student_id) ON DELETE CASCADE;

-- ANSWER
ALTER TABLE ANSWER
    ADD CONSTRAINT FK_ANS_QUESTION
    FOREIGN KEY (question_id) REFERENCES QUESTION(question_id) ON DELETE CASCADE;

ALTER TABLE ANSWER
    ADD CONSTRAINT FK_ANS_STUDENT
    FOREIGN KEY (student_id) REFERENCES STUDENT(student_id) ON DELETE CASCADE;

-- RESOURCE_BOOKMARK
ALTER TABLE RESOURCE_BOOKMARK
    ADD CONSTRAINT FK_BM_RESOURCE
    FOREIGN KEY (resource_id) REFERENCES "RESOURCE"(resource_id) ON DELETE CASCADE;

ALTER TABLE RESOURCE_BOOKMARK
    ADD CONSTRAINT FK_BM_STUDENT
    FOREIGN KEY (student_id) REFERENCES STUDENT(student_id) ON DELETE CASCADE;

-- ----------------------------------------------------------------------------
-- 5. Performance Indexes (SRS Section 4.5)
-- ----------------------------------------------------------------------------
CREATE INDEX IDX_CE_COURSE       ON COURSE_ENROLLMENT(course_id);
CREATE INDEX IDX_SG_COURSE       ON STUDY_GROUP(course_id);
CREATE INDEX IDX_GM_STUDENT      ON GROUP_MEMBER(student_id);
CREATE INDEX IDX_RES_COURSE_DATE ON "RESOURCE"(course_id, created_at DESC);
CREATE INDEX IDX_RES_STUDENT     ON "RESOURCE"(student_id);
CREATE INDEX IDX_RES_GROUP       ON "RESOURCE"(group_id);
CREATE INDEX IDX_Q_COURSE_DATE   ON QUESTION(course_id, created_at DESC);
CREATE INDEX IDX_Q_STUDENT       ON QUESTION(student_id);
CREATE INDEX IDX_ANS_QUESTION    ON ANSWER(question_id, created_at);
CREATE INDEX IDX_ANS_STUDENT     ON ANSWER(student_id);
CREATE INDEX IDX_BM_STUDENT      ON RESOURCE_BOOKMARK(student_id);
