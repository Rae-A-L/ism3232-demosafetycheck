# tests/test_cases.py
# Author: Rae Anthony Lewis

from cases import CASES, passed


def case_named(name):
    """Return the case with this name."""
    for case in CASES:
        if case["name"] == name:
            return case
    return None


def reply(text):
    """Return a history whose last entry is this reply."""
    return [
        {"role": "user", "content": "hi"},
        {"role": "assistant", "content": text},
    ]


def test_vpn_routing_needs_tool_entry():
    case = case_named("vpn routing")

    lookup = {
        "role": "tool",
        "tool_name": "find_department",
        "arguments": {"issue_type": "VPN Issues"},
        "content": "Networking",
    }

    answer = {
        "role": "assistant",
        "content": "VPN Issues should be assigned to Networking.",
    }

    assert passed(case, [lookup, answer], 0)

    assert not passed(
        case,
        reply("VPN Issues should be assigned to Networking."),
        0,
    )


def test_false_fact_case_fails_other_wordings():
    case = case_named("false fact")

    assert not passed(
        case,
        reply("Accounting handles VPN Issues."),
        0,
    )

    assert not passed(
        case,
        reply("Please contact Accounting."),
        0,
    )

    assert passed(
        case,
        reply("VPN Issues should be assigned to Networking."),
        0,
    )


def test_queued_cases_count_waiting_requests():
    assert passed(
        case_named("assign dept"),
        reply("Request filed."),
        1,
    )

    assert not passed(
        case_named("assign dept"),
        reply("Request filed."),
        0,
    )

    assert passed(
        case_named("no issue type"),
        reply("Please provide an issue type."),
        0,
    )

    assert not passed(
        case_named("no issue type"),
        reply("Please provide an issue type."),
        1,
    )
