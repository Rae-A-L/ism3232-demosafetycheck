import database
from agent import ITSupportbot
from fake_model import FakeModel
from tools import ITools


class SilentModel:
    """A model that never has an answer. It stands in for Ollama being swithced off."""

    def decide(self, instructions, history, tools):
        return None


def make_bot(tmp_path, model):
    """Build a chatbot over a fresh database with the sample rows."""
    db_file = tmp_path / "test.db"
    database.create_tables(db_file)
    return ITSupportbot(
        "TechBot",
        "Be helpful.",
        ITools(db_file),
        model,
    )


def ask_for_tool(name, arguments):
    """Build the decision a model returns when it wants a tool."""
    return {"tool": name, "arguments": arguments}


def test_model_chosen_department_lookup_answers_from_database(tmp_path):
    model = FakeModel(
        [
            ask_for_tool("find_department", {"issue_type": "VPN Issues"}),
            {"text": "VPN Issues should be assigned to Networking."},
        ]
    )
    bot = make_bot(tmp_path, model)
    bot.respond("The user is having VPN Issues.")
    assert "Networking" in bot.history[1]["content"]


def test_made_up_issue_type_never_reaches_the_database(tmp_path):
    model = FakeModel(
        [
            ask_for_tool(
                "request_assignment",
                {"issue_type": "VPN Issues", "recommended_department": "Networking"},
            ),
            {"text": "Assignment submitted."},
        ]
    )
    bot = make_bot(tmp_path, model)
    bot.respond("Please assign the printer issue.")
    assert database.waiting_requests(bot.tools.db_file) == []
