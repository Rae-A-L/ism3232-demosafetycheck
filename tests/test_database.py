import database


def make_db(tmp_path):
    db_file = tmp_path / "techbot.db"
    database.create_tables(db_file)
    return db_file


def test_create_tables_twice_adds_no_duplicate_rows(tmp_path):
    db_file = tmp_path / "techbot.db"

    database.create_tables(db_file)
    database.create_tables(db_file)

    assert len(database.all_departments(db_file)) == 5
    assert len(database.all_troubleshooting_guides(db_file)) == 5


def test_find_department_needs_the_exact_issue_type(tmp_path):
    db_file = make_db(tmp_path)

    assert (
        database.find_department(db_file, "VPN Issues")["department_name"]
        == "Networking"
    )

    assert database.find_department(db_file, "vpn") is None


def test_sql_in_issue_type_is_just_text(tmp_path):
    db_file = make_db(tmp_path)
    result = database.find_department(db_file, "'; DROP TABLE departments; --")

    assert result is None


def test_change_requests_get_numbers_and_wait(tmp_path):
    db_file = make_db(tmp_path)

    request_id = database.add_change_request(db_file, "VPN Issues", "Networking")

    assert request_id == 1

    waiting = database.waiting_requests(db_file)

    assert len(waiting) == 1
    assert waiting[0]["status"] == "waiting"


def test_approve_request_changes_status(tmp_path):
    db_file = make_db(tmp_path)
    database.add_change_request(db_file, "VPN Issues", "Networking")

    database.approve_request(db_file, 1)

    request = database.find_request(db_file, 1)

    assert request["status"] == "approved"


def test_reject_request_changes_status(tmp_path):
    db_file = make_db(tmp_path)

    database.add_change_request(db_file, "VPN Issues", "Networking")

    database.reject_request(db_file, 1)

    request = database.find_request(db_file, 1)
    assert request["status"] == "rejected"


def test_department_report_counts_issue_types(tmp_path):
    db_file = make_db(tmp_path)

    report = database.department_report(db_file)

    assert report == [
        {"department_name": "Desktop Support", "issues": 2},
        {"department_name": "Networking", "issues": 2},
        {"department_name": "Service Desk", "issues": 1},
    ]


def test_update_troubleshooting_question(tmp_path):
    db_file = make_db(tmp_path)

    database.update_troubleshooting_question(
        db_file, "VPN Issues", "Is the VPN service currently running in the taskbar?"
    )

    guide = database.find_troubleshooting_guide(db_file, "VPN Issues")
    assert guide["question"] == "Is the VPN service currently running in the taskbar?"


def test_update_troubleshooting_question_leaves_other_rows_alone(tmp_path):
    db_file = make_db(tmp_path)

    database.update_troubleshooting_question(
        db_file, "VPN Issues", "Is the VPN service currently running in the taskbar?"
    )

    guide = database.find_troubleshooting_guide(
        db_file,
        "Password Reset",
    )
    assert guide["question"] == "Has the user verified their identity?"
