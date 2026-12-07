# tools.py
# Author: Rae Anthony Lewis

import database


class ITools:
    """The tools the model may ask for. Every request is checked in run first"""

    def __init__(self, db_file):
        """Remember which database the tools read and write."""
        self.db_file = db_file

    def tool_list(self):
        """Return the tools the model may ask for. They are not called here."""
        return [
            self.find_department,
            self.find_troubleshooting_guide,
            self.request_assignment,
            self.check_request,
        ]

    def find_department(self, issue_type):
        """Find which department handles an issue

        Args:
            issue_type: The issue type, like VPN issues.
        """
        department = database.find_department(self.db_file, issue_type)

        if department is None:
            return "That issue type was not found."

        return f"{issue_type} should be assigned to {department['department_name']}."

    def find_troubleshooting_guide(self, issue_type):
        """Look up a troubleshooting question.

        Args:
            issue_type: The issue type, like VPN Issues.
        """
        guide = database.find_troubleshooting_guide(
            self.db_file,
            issue_type,
        )

        if guide is None:
            return "That issue type was not found."
        return guide["question"]

    def request_assignment(self, issue_type, recommended_department):
        """Request assignment of an issue to a department.

        Args:
            issue_type: The issue type.
            recommended_department: The department name.
        """
        number = database.add_change_request(
            self.db_file,
            issue_type,
            recommended_department,
        )
        return f"Request {number} was sent to staff.The assignment has not changed yet."

    def check_request(self, number):
        """Check what staff decided about a request.

        Args:
            number: The request number.
        """
        try:
            request = database.find_request(
                self.db_file,
                int(number),
            )
        except ValueError:
            return "Request numbers look like 1."
        except OverflowError:
            return f"There is no request {number}."

        if request is None:
            return f"There is no request {number}."

        if request["status"] == "waiting":
            return f"Request {number} is waiting for staff."

        return f"Request {number} was {request['status']}."

    def run(self, name, arguments, history):
        """Check one tool request. Run the tool only if every check passes."""

        if name == "find_department":
            issue_type = self.clean(arguments, "issue_type")

            if issue_type == "":
                return "The issue type is missing."

            if not self.customer_said(history, issue_type):
                return "The user has not given that issue type."
            return self.find_department(issue_type)
        if name == "find_troubleshooting_guide":
            issue_type = self.clean(arguments, "issue_type")

            if issue_type == "":
                return "The issue type is missing."

            if not self.customer_said(history, issue_type):
                return "The user has not given that issue type."
            return self.find_troubleshooting_guide(issue_type)
        if name == "request_assignment":
            issue_type = self.clean(arguments, "issue_type")
            recommended_department = self.clean(
                arguments,
                "recommended_department",
            )
            if issue_type == "" or recommended_department == "":
                return "The issue type and recommended department are both needed."

            if not self.customer_said(history, issue_type):
                return "The user has not given that issue type."
            return self.request_assignment(
                issue_type,
                recommended_department,
            )
        if name == "check_request":
            number = self.clean(arguments, "number")
            if number == "":
                return "The request number is missing."
            return self.check_request(number)
        return f"There is no tool named {name}."

    def clean(self, arguments, key):
        """Return one argument as text without extra spaces, or "" if it is missing."""
        return str(arguments.get(key, "")).strip()

    def words(self, text):
        """Return text in lower case as whole words, without ?.!,# around each word."""
        cleaned = []
        for word in text.lower().split():
            cleaned.append(word.strip("?.!,#"))
        return " " + " ".join(cleaned) + " "

    def customer_said(self, history, text):
        """Return True if the customer typed text as whole words."""
        wanted = self.words(text)
        for message in history:
            if message["role"] == "user" and wanted in self.words(message["content"]):
                return True
        return False
