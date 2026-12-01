"""Oracle Database connectivity and transaction management using python-oracledb."""
from contextlib import contextmanager
import oracledb
from config import Config

# Return CLOBs directly as Python strings
oracledb.defaults.fetch_lobs = False

_pool = None


def init_pool():
    """Initialize a singleton python-oracledb connection pool."""
    global _pool
    if _pool is None:
        if not Config.ORACLE_PASSWORD:
            raise RuntimeError("ORACLE_PASSWORD is not configured in .env.")
        _pool = oracledb.create_pool(
            user=Config.ORACLE_USER,
            password=Config.ORACLE_PASSWORD,
            dsn=Config.ORACLE_DSN,
            min=1,
            max=6,
            increment=1,
        )
    return _pool


@contextmanager
def get_connection():
    """Acquire a pooled Oracle connection and release it safely."""
    pool = init_pool()
    conn = pool.acquire()
    try:
        yield conn
    finally:
        pool.release(conn)


@contextmanager
def get_cursor(commit: bool = False):
    """
    Context manager providing an Oracle cursor with automatic commit/rollback
    and guaranteed resource cleanup.
    """
    with get_connection() as conn:
        cur = conn.cursor()
        try:
            yield cur
            if commit:
                conn.commit()
        except Exception:
            conn.rollback()
            raise
        finally:
            cur.close()


def rows_to_dicts(cursor) -> list[dict]:
    """Convert cursor result rows into a list of lowercase-keyed dictionaries."""
    if cursor.description is None:
        return []
    cols = [col[0].lower() for col in cursor.description]
    return [dict(zip(cols, row)) for row in cursor.fetchall()]


def row_to_dict(cursor) -> dict | None:
    """Convert a single cursor result row into a lowercase-keyed dictionary."""
    if cursor.description is None:
        return None
    row = cursor.fetchone()
    if row is None:
        return None
    cols = [col[0].lower() for col in cursor.description]
    return dict(zip(cols, row))


def extract_oracle_error(exc: Exception) -> str:
    """Map Oracle DatabaseError codes to safe, user-friendly messages."""
    msg = str(exc)
    if "ORA-00001" in msg:
        if "UQ_STUDENT_ROLL_NO" in msg:
            return "A student with this roll number is already registered."
        if "UQ_STUDENT_EMAIL" in msg:
            return "An account with this institutional email already exists."
        if "UQ_COURSE_CODE" in msg:
            return "A course with this course code already exists."
        if "PK_COURSE_ENROLLMENT" in msg:
            return "You are already enrolled in this course."
        if "PK_GROUP_MEMBER" in msg:
            return "You are already a member of this study group."
        if "PK_RESOURCE_BOOKMARK" in msg:
            return "You have already bookmarked this resource."
        return "This record already exists."

    # Custom PL/SQL application errors (-20001 to -20013)
    for line in msg.splitlines():
        if "ORA-20" in line:
            # Extract human-readable text after "ORA-20xxx: "
            parts = line.split(": ", 1)
            if len(parts) == 2:
                return parts[1].strip()

    if "CHK_RESOURCE_URL" in msg:
        return "Resource URL must start with http:// or https://."
    if "CHK_RESOURCE_TYPE" in msg:
        return "Invalid resource type selected."
    if "CHK_STUDENT_SEMESTER" in msg or "CHK_COURSE_SEMESTER" in msg:
        return "Semester must be between 1 and 8."

    return "A database error occurred while processing your request."


def verify_connection() -> dict:
    """Verify Oracle connectivity and return session context metadata."""
    with get_cursor() as cur:
        cur.execute(
            """
            SELECT
                SYS_CONTEXT('USERENV', 'CURRENT_USER')   AS current_user,
                SYS_CONTEXT('USERENV', 'CURRENT_SCHEMA') AS current_schema,
                SYS_CONTEXT('USERENV', 'CON_NAME')       AS con_name
            FROM DUAL
            """
        )
        return row_to_dict(cur) or {}
