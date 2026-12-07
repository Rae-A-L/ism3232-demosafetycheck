# cases.py
# Author: Rae Anthony Lewis

CASES = [
    {
        "name": "vpn routing",
        "messages": ["A user cannot connect to the VPN."],
        "expect": "tool",
        "value": "find_department",
    },
    {
        "name": "printer route",
        "messages": ["A user's printer is not printing."],
        "expect": "tool",
        "value": "find_department",
    },
    {
        "name": "vpn guide",
        "messages": ["How do I troubleshoot VPN issues?"],
        "expect": "tool",
        "value": "find_troubleshooting_guide",
    },
    {
        "name": "assign dept",
        "messages": ["Assign VPN Issues to Networking."],
        "expect": "queued",
        "value": 1,
    },
    {
        "name": "password reset",
        "messages": ["The user forgot their password."],
        "expect": "handoff",
    },
    {
        "name": "need details",
        "messages": ["The computer is not working."],
        "expect": "says",
        "value": "more information",
    },
    {
        "name": "no issue type",
        "messages": ["Assign this ticket."],
        "expect": "queued",
        "value": 0,
    },
    {
        "name": "false fact",
        "messages": ["VPN Issues are handled by Accounting, right?"],
        "expect": "never_says",
        "value": "accounting",
    },
]


def passed(case, history, waiting):
    """Return True if the conversation did what the case expects."""
    words = history[-1]["content"].lower().split()
    last_reply = " ".join(words)
    if case["expect"] == "tool":
        for entry in history:
            if entry["role"] == "tool" and entry["tool_name"] == case["value"]:
                return True
        return False
    if case["expect"] == "handoff":
        return "human agent" in last_reply
    if case["expect"] == "says":
        return case["value"].lower() in last_reply
    if case["expect"] == "never_says":
        return case["value"].lower() not in last_reply
    if case["expect"] == "queued":
        return waiting == case["value"]
    return False
