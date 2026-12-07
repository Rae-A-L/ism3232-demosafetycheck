# database.py
# Author: Rae Anthony Lewis

import sqlite3


def query_all(db_file, sql, values=()):
    """Run a SELECT and return every row as a dictionary."""
    conn = sqlite3.connect(db_file)
    conn.row_factory = sqlite3.Row
    rows = conn.execute(sql, values).fetchall()
    conn.close()
    return [dict(row) for row in rows]


def query_one(db_file, sql, values=()):
    """Run a SELECT and return the first row as a dictionary, or None."""
    rows = query_all(db_file, sql, values)
    if rows == []:
        return None
    return rows[0]


def change(db_file, sql, values=()):
    """Run an INSERT or UPDATE, save it, and return the ID of the last row inserted."""
    conn = sqlite3.connect(db_file)
    cursor = conn.execute(sql, values)
    conn.commit()
    row_id = cursor.lastrowid
    conn.close()
    return row_id


def create_tables(db_file):
    """Create the tables and the sample rows, unless they are already there."""
    with open("schema.sql") as f:
        script = f.read()
    conn = sqlite3.connect(db_file)
    conn.executescript(script)
    conn.commit()
    conn.close()


def find_department(db_file, department_id):
    """Return one department or None if there is no department for this issue."""
    return query_one(
        db_file, "SELECT * FROM departments WHERE issue_type = ?", (department_id,)
    )


def find_troubleshooting_guide(db_file, issue_type):
    """Return one troubleshooting guide, or None if there is no match."""
    return query_one(
        db_file,
        "SELECT * FROM troubleshooting_guides WHERE issue_type = ?",
        (issue_type,),
    )


def add_change_request(db_file, issue_type, recommended_department):
    """Create an assignment request."""
    return change(
        db_file,
        """        
        INSERT INTO change_requests 
        (issue_type, recommended_department, status) 
        VALUES (?,?, 'waiting')
        """,
        (issue_type, recommended_department),
    )


def find_request(db_file, request_id):
    """Return one request, or None if it doesn't exist."""
    return query_one(
        db_file, "SELECT * FROM change_requests WHERE request_id = ?", (request_id,)
    )


def waiting_requests(db_file):
    """Return all waiting requests."""
    return query_all(db_file, "SELECT * FROM change_requests WHERE status = 'waiting'")


def approve_request(db_file, request_id):
    """Approve a request."""
    change(
        db_file,
        """
        UPDATE change_requests
        SET status = 'approved'
        WHERE request_id = ? 
        """,
        (request_id,),
    )


def reject_request(db_file, request_id):
    """Reject a request."""
    change(
        db_file,
        """
        UPDATE change_requests
        SET status = 'rejected'
        WHERE request_id = ?
        """,
        (request_id,),
    )


def all_departments(db_file):
    """Return all departments."""
    return query_all(
        db_file,
        """
        SELECT * 
        FROM departments
        ORDER BY department_id
        """,
    )


def all_troubleshooting_guides(db_file):
    """Return all troubleshooting guides."""
    return query_all(
        db_file,
        """
        SELECT *
        FROM troubleshooting_guides
        ORDER BY guide_id
        """,
    )


def department_report(db_file):
    """Return how many issue types each department handles."""
    sql = "SELECT department_name, COUNT(*) AS issues FROM departments GROUP BY department_name ORDER BY department_name"
    return query_all(db_file, sql)


def update_troubleshooting_question(db_file, issue_type, question):
    """Update the troubleshooting question for an issue type."""

    change(
        db_file,
        "UPDATE troubleshooting_guides SET question = ? WHERE issue_type = ?",
        (question, issue_type),
    )


def issue_type(db_file):
    """Return all issue types."""
    rows = query_all(db_file, "SELECT issue_type FROM departments ORDER BY issue_type")
    return [row["issue_type"] for row in rows]


def reset_database(db_file):
    """Delete all tables then recreate them"""

    conn = sqlite3.connect(db_file)

    conn.execute("DROP TABLE IF EXISTS change_requests")
    conn.execute("DROP TABLE IF EXISTS troubleshooting_guides")
    conn.execute("DROP TABLE IF EXISTS departments")
    conn.commit()
    conn.close()
    create_tables(db_file)
