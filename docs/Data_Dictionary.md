# CampusConnect – Data Dictionary (SRS v2.0 + Approved Baseline)

**Database:** Oracle AI Database 26ai Free (`localhost:1521/FREEPDB1`)  
**Schema:** `CAMPUSCONNECT`

## Approved SRS v2.0 Schema Additions
1. `STUDENT.password_hash` (`VARCHAR2(255) NOT NULL`): Stores salted adaptive password hashes (FR-02, NFR-02).
2. `STUDENT.role` (`VARCHAR2(20) DEFAULT 'STUDENT' NOT NULL`, `CHECK (role IN ('STUDENT', 'ADMIN'))`): Enforces role-based access (FR-16, BR-12).
3. `STUDENT.is_active` (`CHAR(1) DEFAULT 'Y' NOT NULL`, `CHECK (is_active IN ('Y', 'N'))`): Supports soft deactivation in Student Management.
4. `COURSE.is_active` (`CHAR(1) DEFAULT 'Y' NOT NULL`, `CHECK (is_active IN ('Y', 'N'))`): Supports course deactivation (FR-17).
5. `LEAVE_STUDY_GROUP` procedure: Enforces the sole-`ADMIN` leave rule without `ORA-04091` mutating-table errors.

---

## Core Tables (9)

### 1. `STUDENT`
| Column | Data Type | Nullable | Default | Constraints | Description |
|--------|-----------|----------|---------|-------------|-------------|
| `student_id` | `NUMBER` | NO | `IDENTITY` | `PK` | Surrogate primary key |
| `roll_no` | `VARCHAR2(30)` | NO | — | `UQ_STUDENT_ROLL_NO` | Unique university roll number (BR-01) |
| `full_name` | `VARCHAR2(120)` | NO | — | — | Student's full name |
| `email` | `VARCHAR2(150)` | NO | — | `UQ_STUDENT_EMAIL` | Unique institutional email (BR-01) |
| `password_hash` | `VARCHAR2(255)` | NO | — | — | Salted adaptive hash |
| `role` | `VARCHAR2(20)` | NO | `'STUDENT'` | `CHK_STUDENT_ROLE` | `'STUDENT'` or `'ADMIN'` |
| `department` | `VARCHAR2(100)` | NO | — | — | Academic department |
| `semester` | `NUMBER(2)` | NO | — | `CHK_STUDENT_SEMESTER` | `1` to `8` |
| `city` | `VARCHAR2(80)` | YES | — | — | City |
| `bio` | `VARCHAR2(500)` | YES | — | — | Short academic bio |
| `is_active` | `CHAR(1)` | NO | `'Y'` | `CHK_STUDENT_ACTIVE` | `'Y'` or `'N'` |
| `created_at` | `TIMESTAMP` | NO | `SYSTIMESTAMP` | — | Account creation timestamp |

### 2. `COURSE`
| Column | Data Type | Nullable | Default | Constraints | Description |
|--------|-----------|----------|---------|-------------|-------------|
| `course_id` | `NUMBER` | NO | `IDENTITY` | `PK` | Surrogate primary key |
| `course_code` | `VARCHAR2(20)` | NO | — | `UQ_COURSE_CODE` | Unique course code (e.g. `CS201`) |
| `course_name` | `VARCHAR2(150)` | NO | — | — | Course title |
| `department` | `VARCHAR2(100)` | NO | — | — | Offering department |
| `semester` | `NUMBER(2)` | NO | — | `CHK_COURSE_SEMESTER` | `1` to `8` |
| `is_active` | `CHAR(1)` | NO | `'Y'` | `CHK_COURSE_ACTIVE` | `'Y'` (active) or `'N'` (deactivated) |

### 3. `COURSE_ENROLLMENT`
| Column | Data Type | Nullable | Default | Constraints | Description |
|--------|-----------|----------|---------|-------------|-------------|
| `student_id` | `NUMBER` | NO | — | `PK_COURSE_ENROLLMENT`, `FK_CE_STUDENT (ON DELETE CASCADE)` | Enrolled student |
| `course_id` | `NUMBER` | NO | — | `PK_COURSE_ENROLLMENT`, `FK_CE_COURSE (ON DELETE CASCADE)` | Enrolled course |
| `enrolled_at` | `TIMESTAMP` | NO | `SYSTIMESTAMP` | — | Enrollment timestamp |

### 4. `STUDY_GROUP`
| Column | Data Type | Nullable | Default | Constraints | Description |
|--------|-----------|----------|---------|-------------|-------------|
| `group_id` | `NUMBER` | NO | `IDENTITY` | `PK` | Surrogate primary key |
| `course_id` | `NUMBER` | NO | — | `FK_SG_COURSE (ON DELETE CASCADE)` | Linked course (BR-05) |
| `group_name` | `VARCHAR2(120)` | NO | — | — | Study group name |
| `description` | `VARCHAR2(500)` | YES | — | — | Group focus/description |
| `created_by` | `NUMBER` | NO | — | `FK_SG_CREATOR (ON DELETE CASCADE)` | Creator student ID |
| `created_at` | `TIMESTAMP` | NO | `SYSTIMESTAMP` | — | Creation timestamp |

### 5. `GROUP_MEMBER`
| Column | Data Type | Nullable | Default | Constraints | Description |
|--------|-----------|----------|---------|-------------|-------------|
| `group_id` | `NUMBER` | NO | — | `PK_GROUP_MEMBER`, `FK_GM_GROUP (ON DELETE CASCADE)` | Study group |
| `student_id` | `NUMBER` | NO | — | `PK_GROUP_MEMBER`, `FK_GM_STUDENT (ON DELETE CASCADE)` | Member student |
| `member_role` | `VARCHAR2(20)` | NO | `'MEMBER'` | `CHK_GROUP_MEMBER_ROLE` | `'ADMIN'` or `'MEMBER'` |
| `joined_at` | `TIMESTAMP` | NO | `SYSTIMESTAMP` | — | Join timestamp |

### 6. `RESOURCE`
| Column | Data Type | Nullable | Default | Constraints | Description |
|--------|-----------|----------|---------|-------------|-------------|
| `resource_id` | `NUMBER` | NO | `IDENTITY` | `PK` | Surrogate primary key |
| `course_id` | `NUMBER` | NO | — | `FK_RES_COURSE (ON DELETE CASCADE)` | Associated course |
| `student_id` | `NUMBER` | NO | — | `FK_RES_STUDENT (ON DELETE CASCADE)` | Contributor student |
| `group_id` | `NUMBER` | YES | — | `FK_RES_GROUP (ON DELETE SET NULL)` | Optional study group |
| `title` | `VARCHAR2(200)` | NO | — | — | Resource title |
| `description` | `VARCHAR2(1000)` | YES | — | — | Resource summary |
| `resource_type` | `VARCHAR2(30)` | NO | — | `CHK_RESOURCE_TYPE` | `NOTES`, `PDF`, `VIDEO`, `TUTORIAL`, `SLIDES`, `LINK` |
| `resource_url` | `VARCHAR2(500)` | NO | — | `CHK_RESOURCE_URL` | `http://` or `https://` URL |
| `created_at` | `TIMESTAMP` | NO | `SYSTIMESTAMP` | — | Creation timestamp |

### 7. `QUESTION`
| Column | Data Type | Nullable | Default | Constraints | Description |
|--------|-----------|----------|---------|-------------|-------------|
| `question_id` | `NUMBER` | NO | `IDENTITY` | `PK` | Surrogate primary key |
| `course_id` | `NUMBER` | NO | — | `FK_Q_COURSE (ON DELETE CASCADE)` | Course context |
| `student_id` | `NUMBER` | NO | — | `FK_Q_STUDENT (ON DELETE CASCADE)` | Question author |
| `question_title` | `VARCHAR2(250)` | NO | — | — | Question headline |
| `question_text` | `CLOB` | NO | — | — | Detailed question body |
| `created_at` | `TIMESTAMP` | NO | `SYSTIMESTAMP` | — | Creation timestamp |

### 8. `ANSWER`
| Column | Data Type | Nullable | Default | Constraints | Description |
|--------|-----------|----------|---------|-------------|-------------|
| `answer_id` | `NUMBER` | NO | `IDENTITY` | `PK` | Surrogate primary key |
| `question_id` | `NUMBER` | NO | — | `FK_ANS_QUESTION (ON DELETE CASCADE)` | Parent question |
| `student_id` | `NUMBER` | NO | — | `FK_ANS_STUDENT (ON DELETE CASCADE)` | Answering student |
| `answer_text` | `CLOB` | NO | — | — | Answer body |
| `created_at` | `TIMESTAMP` | NO | `SYSTIMESTAMP` | — | Creation timestamp |

### 9. `RESOURCE_BOOKMARK`
| Column | Data Type | Nullable | Default | Constraints | Description |
|--------|-----------|----------|---------|-------------|-------------|
| `resource_id` | `NUMBER` | NO | — | `PK_RESOURCE_BOOKMARK`, `FK_BM_RESOURCE (ON DELETE CASCADE)` | Bookmarked resource |
| `student_id` | `NUMBER` | NO | — | `PK_RESOURCE_BOOKMARK`, `FK_BM_STUDENT (ON DELETE CASCADE)` | Student |
| `bookmarked_at` | `TIMESTAMP` | NO | `SYSTIMESTAMP` | — | Bookmark timestamp |
