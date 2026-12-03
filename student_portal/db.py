"""SQLite database helpers, schema initialization, and CRUD queries."""

from pathlib import Path
import sqlite3

from flask import abort, current_app, g


INITIAL_STUDENTS = [
    (
        "24-ST-022",
        "Abdul Basit",
        "Software Engineering",
        "4th Semester",
        "abdul.basit@university.edu",
        "Active",
        "Lab 08 author — focused on backend web architecture and clean interfaces.",
    ),
    (
        "24-ST-008",
        "Zainab Raza",
        "Computer Science",
        "4th Semester",
        "zainab.raza@university.edu",
        "Active",
        "Database study group coordinator and peer tutor.",
    ),
    (
        "24-ST-034",
        "Hamza Siddiqui",
        "Data Science",
        "3rd Semester",
        "hamza.siddiqui@university.edu",
        "Active",
        "Building Python ETL scripts for campus analytics.",
    ),
    (
        "23-ST-011",
        "Ayesha Khan",
        "Software Engineering",
        "6th Semester",
        "ayesha.khan@university.edu",
        "On Leave",
        "Approved summer industry internship placement.",
    ),
]

SORT_CLAUSES = {
    "name": "full_name COLLATE NOCASE ASC",
    "roll": "roll_number COLLATE NOCASE ASC",
    "newest": "id DESC",
}


def get_db():
    """Return the request-scoped SQLite connection."""
    if "db" not in g:
        db_path = Path(current_app.config["DATABASE"])
        db_path.parent.mkdir(parents=True, exist_ok=True)
        conn = sqlite3.connect(db_path)
        conn.row_factory = sqlite3.Row
        g.db = conn
    return g.db


def close_db(_error=None):
    """Close the SQLite connection at the end of the application context."""
    db = g.pop("db", None)
    if db is not None:
        db.close()


def init_db():
    """Create tables if needed and seed initial student records once."""
    db = get_db()
    db.executescript(
        """
        CREATE TABLE IF NOT EXISTS students (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            roll_number TEXT NOT NULL UNIQUE,
            full_name TEXT NOT NULL,
            department TEXT NOT NULL,
            semester TEXT NOT NULL,
            email TEXT NOT NULL DEFAULT '',
            status TEXT NOT NULL DEFAULT 'Active',
            notes TEXT NOT NULL DEFAULT '',
            created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
            updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
        );

        CREATE TABLE IF NOT EXISTS portal_meta (
            key TEXT PRIMARY KEY,
            value TEXT NOT NULL
        );
        """
    )

    seeded = db.execute(
        "SELECT value FROM portal_meta WHERE key = 'seeded_v1'"
    ).fetchone()
    if seeded is None:
        db.executemany(
            """
            INSERT INTO students (roll_number, full_name, department, semester, email, status, notes)
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            INITIAL_STUDENTS,
        )
        db.execute(
            "INSERT INTO portal_meta (key, value) VALUES ('seeded_v1', 'true')"
        )
    db.commit()


def list_students(query="", status="All", sort="name"):
    """Fetch filtered and sorted student records."""
    conditions = []
    params = []

    if query:
        like_term = f"%{query}%"
        conditions.append(
            "(roll_number LIKE ? OR full_name LIKE ? OR department LIKE ? OR email LIKE ?)"
        )
        params.extend([like_term, like_term, like_term, like_term])

    if status and status != "All":
        conditions.append("status = ?")
        params.append(status)

    where_sql = f"WHERE {' AND '.join(conditions)}" if conditions else ""
    order_sql = SORT_CLAUSES.get(sort, SORT_CLAUSES["name"])

    sql = f"SELECT * FROM students {where_sql} ORDER BY {order_sql}"
    return get_db().execute(sql, params).fetchall()


def get_dashboard_stats():
    """Return aggregate counts for the dashboard summary strip."""
    db = get_db()
    row = db.execute(
        """
        SELECT
            COUNT(*) AS total,
            SUM(CASE WHEN status = 'Active' THEN 1 ELSE 0 END) AS active_count,
            SUM(CASE WHEN status = 'On Leave' THEN 1 ELSE 0 END) AS leave_count,
            COUNT(DISTINCT department) AS department_count
        FROM students
        """
    ).fetchone()
    return {
        "total": row["total"] or 0,
        "active": row["active_count"] or 0,
        "on_leave": row["leave_count"] or 0,
        "departments": row["department_count"] or 0,
    }


def get_student_or_404(student_id):
    """Fetch one student by primary key or raise a 404 response."""
    student = (
        get_db()
        .execute("SELECT * FROM students WHERE id = ?", (student_id,))
        .fetchone()
    )
    if student is None:
        abort(404, description="The requested student record could not be found.")
    return student


def roll_number_exists(roll_number, exclude_id=None):
    """Check whether another student already uses the given roll number."""
    db = get_db()
    if exclude_id is None:
        row = db.execute(
            "SELECT id FROM students WHERE UPPER(roll_number) = UPPER(?)",
            (roll_number,),
        ).fetchone()
    else:
        row = db.execute(
            "SELECT id FROM students WHERE UPPER(roll_number) = UPPER(?) AND id != ?",
            (roll_number, exclude_id),
        ).fetchone()
    return row is not None


def create_student(data):
    """Insert a new student record and return its generated ID."""
    db = get_db()
    cursor = db.execute(
        """
        INSERT INTO students (roll_number, full_name, department, semester, email, status, notes)
        VALUES (?, ?, ?, ?, ?, ?, ?)
        """,
        (
            data["roll_number"],
            data["full_name"],
            data["department"],
            data["semester"],
            data["email"],
            data["status"],
            data["notes"],
        ),
    )
    db.commit()
    return cursor.lastrowid


def update_student(student_id, data):
    """Update an existing student record and refresh updated_at."""
    db = get_db()
    db.execute(
        """
        UPDATE students
        SET roll_number = ?,
            full_name = ?,
            department = ?,
            semester = ?,
            email = ?,
            status = ?,
            notes = ?,
            updated_at = CURRENT_TIMESTAMP
        WHERE id = ?
        """,
        (
            data["roll_number"],
            data["full_name"],
            data["department"],
            data["semester"],
            data["email"],
            data["status"],
            data["notes"],
            student_id,
        ),
    )
    db.commit()


def delete_student(student_id):
    """Permanently delete a student record by ID."""
    db = get_db()
    db.execute("DELETE FROM students WHERE id = ?", (student_id,))
    db.commit()
