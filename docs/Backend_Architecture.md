# CampusConnect – Backend Architecture

## 1. Overview
CampusConnect uses a strict three-tier architecture:
- **Presentation Tier:** Jinja2 HTML5 templates, CSS3 (`static/css/style.css`), and Vanilla JavaScript (`static/js/main.js`).
- **Application Tier:** Python Flask (`app.py`), modular Blueprints (`routes/`), business & authentication services (`services/`), and configuration (`config.py`).
- **Database Tier:** Oracle AI Database 26ai Free (`CAMPUSCONNECT@localhost:1521/FREEPDB1`) accessed via `python-oracledb` connection pooling (`db.py`).

## 2. Module Responsibilities
| File | Responsibility |
|------|----------------|
| `app.py` | Application factory, pool initialization, global CSRF enforcement, error handlers (`404`, `500`), Blueprint registration. |
| `config.py` | Loads `.env` (`ORACLE_USER`, `ORACLE_PASSWORD`, `ORACLE_DSN`, `FLASK_SECRET_KEY`) and configures `HttpOnly`/`SameSite=Lax` session cookies. |
| `db.py` | Manages the `oracledb.create_pool()` singleton, `get_connection()` / `get_cursor()` context managers with commit/rollback, `fetch_lobs = False` for CLOBs, and Oracle error mapping. |
| `services/decorators.py` | `@login_required`, `@admin_required`, and `hmac.compare_digest` CSRF token helpers. |
| `services/auth_service.py` | `register_student()` (Werkzeug password hashing, forces `role='STUDENT'`) and `authenticate_user()` (rejects `is_active != 'Y'`). |
| `services/database_service.py` | Parameterized SQL & PL/SQL calls (`ENROLL_STUDENT`, `CREATE_STUDY_GROUP`, `LEAVE_STUDY_GROUP`, `RESOURCE_COUNT_FOR_COURSE`, `IS_STUDENT_ENROLLED`, and reporting views). |
| `routes/*.py` | HTTP request parsing, server-side validation, flash messaging, and template rendering across 7 Blueprints. |
