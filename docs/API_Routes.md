# CampusConnect – API & Route Inventory

All state-changing `POST` routes require a valid session `csrf_token`.

| Method | Route | Access | Description |
|--------|-------|--------|-------------|
| `GET` | `/` | Public | Landing page (redirects authenticated users by role) |
| `GET/POST` | `/register` | Public | Student registration (`role='STUDENT'` enforced) |
| `GET/POST` | `/login` | Public | Login via email or roll number |
| `POST` | `/logout` | Authenticated | Clears session |
| `GET` | `/dashboard` | Student/Admin | Student dashboard KPIs & recent activity |
| `GET/POST` | `/profile` | Student/Admin | View/update profile fields |
| `GET` | `/reports` | Student/Admin | Student academic reports |
| `GET` | `/courses` | Student/Admin | Search/filter active course catalogue |
| `GET` | `/courses/<course_id>` | Student/Admin | Course details, resources, groups, Q&A |
| `POST` | `/courses/<course_id>/enroll` | Student/Admin | Calls `ENROLL_STUDENT` procedure |
| `GET` | `/my-courses` | Student/Admin | Enrolled courses list |
| `GET/POST` | `/groups` | Student/Admin | List/filter or create study group (`CREATE_STUDY_GROUP`) |
| `GET` | `/groups/<group_id>` | Student/Admin | Group details, members (`ADMIN`/`MEMBER`), resources |
| `POST` | `/groups/<group_id>/join` | Student/Admin | Join group (enrollment trigger validated) |
| `POST` | `/groups/<group_id>/leave` | Student/Admin | Calls `LEAVE_STUDY_GROUP` (sole-admin protected) |
| `GET` | `/resources` | Student/Admin | Resource library with course/type/search filters |
| `GET/POST` | `/resources/new` | Student/Admin | Share external resource (enrollment & group-course validated) |
| `GET` | `/resources/<resource_id>` | Student/Admin | Resource details & bookmark status |
| `POST` | `/resources/<resource_id>/bookmark` | Student/Admin | Add bookmark (`RESOURCE_BOOKMARK`) |
| `POST` | `/resources/<resource_id>/bookmark/remove` | Student/Admin | Remove bookmark |
| `GET` | `/bookmarks` | Student/Admin | Saved bookmarks list |
| `GET/POST` | `/questions` | Student/Admin | Q&A board with filters & ask question form |
| `GET` | `/questions/<question_id>` | Student/Admin | Question details & answers |
| `POST` | `/questions/<question_id>/answers` | Student/Admin | Submit answer (self-answer blocked by trigger) |
| `GET` | `/admin` | Admin Only | Admin dashboard KPIs & course stats |
| `GET/POST` | `/admin/courses` | Admin Only | Create, update, activate/deactivate courses |
| `GET/POST` | `/admin/students` | Admin Only | Search students & toggle `is_active` (no physical delete) |
| `GET` | `/admin/reports` | Admin Only | System analytics (all 5 SRS Section 5.7 reports) |
