# CampusConnect – Integration Testing Report

**Date:** 2 December 2026  
**Database:** Oracle AI Database 26ai Free (`CAMPUSCONNECT@localhost:1521/FREEPDB1`)  
**Test Suite:** `tests/test_campusconnect.py`

## Results Summary (18/18 Scenarios Passed)
| # | Test Scenario | Result | Verification |
|---|---------------|--------|--------------|
| 1 | Database connection | PASS | `CURRENT_USER=CAMPUSCONNECT`, `CURRENT_SCHEMA=CAMPUSCONNECT`, `CON_NAME=FREEPDB1` |
| 2 | Student registration | PASS | Row inserted in `STUDENT` with `role='STUDENT'` and Werkzeug hash |
| 3 | Student login | PASS | Authenticated session created, redirected to `/dashboard` |
| 4 | Invalid password handling | PASS | HTTP 401 with generic invalid credentials message |
| 5 | Inactive student login rejection | PASS | HTTP 401 rejecting deactivated account (`is_active='N'`) |
| 6 | Admin login | PASS | Authenticated `ADMIN` redirected to `/admin` |
| 7 | Role-based page protection | PASS | Student accessing `/admin` denied and redirected |
| 8 | Course enrollment | PASS | `ENROLL_STUDENT` created row in `COURSE_ENROLLMENT` |
| 9 | Duplicate enrollment prevention | PASS | Rejected cleanly via `ORA-20001` |
| 10 | Study group creation | PASS | `CREATE_STUDY_GROUP` + trigger assigned `ADMIN` role |
| 11 | Study group joining and leaving | PASS | `GROUP_MEMBER` inserted and removed via `LEAVE_STUDY_GROUP` |
| 12 | Resource sharing | PASS | Row inserted in `"RESOURCE"` |
| 13 | Resource bookmarking | PASS | Row inserted & deleted in `RESOURCE_BOOKMARK` |
| 14 | Question creation | PASS | Row inserted in `QUESTION` |
| 15 | Answer submission | PASS | Peer row inserted in `ANSWER` |
| 16 | Self-answer prevention | PASS | `TRG_CHECK_NO_SELF_ANSWER` blocked self-answer (`ORA-20007`) |
| 17 | Admin course management | PASS | Course created and toggled `is_active` `'Y'` -> `'N'` |
| 18 | Student activation/deactivation | PASS | Student toggled `is_active='N'` without physical deletion |
