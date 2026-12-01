"""Authentication and student registration service."""
import re
from werkzeug.security import check_password_hash, generate_password_hash
import oracledb
from db import extract_oracle_error, get_cursor, row_to_dict


def register_student(
    roll_no: str,
    full_name: str,
    email: str,
    password: str,
    department: str,
    semester: int,
    city: str = "",
    bio: str = "",
) -> tuple[bool, str, int | None]:
    """
    Register a new student account.
    Always forces role='STUDENT' and is_active='Y'.
    """
    roll_no = roll_no.strip().upper()
    full_name = full_name.strip()
    email = email.strip().lower()
    department = department.strip()
    city = city.strip() if city else None
    bio = bio.strip() if bio else None

    if not roll_no or not full_name or not email or not department:
        return False, "All required fields must be filled in.", None
    if not re.match(r"^[^@\s]+@[^@\s]+\.[^@\s]+$", email):
        return False, "Please enter a valid institutional email address.", None
    if not (1 <= semester <= 8):
        return False, "Semester must be between 1 and 8.", None
    if len(password) < 6:
        return False, "Password must be at least 6 characters long.", None

    password_hash = generate_password_hash(password)

    try:
        with get_cursor(commit=True) as cur:
            new_id_var = cur.var(int)
            cur.execute(
                """
                INSERT INTO STUDENT (
                    roll_no, full_name, email, password_hash,
                    role, department, semester, city, bio, is_active
                ) VALUES (
                    :roll_no, :full_name, :email, :password_hash,
                    'STUDENT', :department, :semester, :city, :bio, 'Y'
                )
                RETURNING student_id INTO :new_id
                """,
                {
                    "roll_no": roll_no,
                    "full_name": full_name,
                    "email": email,
                    "password_hash": password_hash,
                    "department": department,
                    "semester": semester,
                    "city": city,
                    "bio": bio,
                    "new_id": new_id_var,
                },
            )
            val = new_id_var.getvalue()
            student_id = val[0] if isinstance(val, list) else val
            return True, "Registration successful! You can now log in.", int(student_id)
    except oracledb.DatabaseError as exc:
        return False, extract_oracle_error(exc), None


def authenticate_user(identifier: str, password: str) -> tuple[bool, str, dict | None]:
    """
    Authenticate by email or roll_no and password.
    Rejects inactive accounts (is_active != 'Y').
    """
    ident = identifier.strip()
    if not ident or not password:
        return False, "Please enter both your email/roll number and password.", None

    with get_cursor() as cur:
        cur.execute(
            """
            SELECT student_id, roll_no, full_name, email, password_hash,
                   role, department, semester, is_active
            FROM STUDENT
            WHERE LOWER(email) = LOWER(:ident)
               OR UPPER(roll_no) = UPPER(:ident)
            """,
            {"ident": ident},
        )
        user = row_to_dict(cur)

    if not user:
        return False, "Invalid credentials. Please check your email/roll number and password.", None

    if user["is_active"] != "Y":
        return False, "Your account is deactivated. Please contact the portal administrator.", None

    try:
        valid_pw = check_password_hash(user["password_hash"], password)
    except ValueError:
        valid_pw = False

    if not valid_pw:
        return False, "Invalid credentials. Please check your email/roll number and password.", None

    user.pop("password_hash", None)
    return True, "Welcome back!", user
