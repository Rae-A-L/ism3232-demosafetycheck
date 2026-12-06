# app.py
# Author: Rae Anthony Lewis

import streamlit as st

from agent import ITSupportbot
from database import (
    all_departments,
    approve_request,
    create_tables,
    department_report,
    issue_type,
    reject_request,
    update_troubleshooting_question,
    waiting_requests,
)
from fallback_model import FallbackModel
from keyword_model import KeywordModel
from ollama_model import OllamaModel
from settings import DB_FILE, INSTRUCTIONS, MODEL_NAME
from tools import ITools

COURSE_MODEL = "Course model, keyword rules if it is down"
KEYWORDS_ONLY = "Keyword rules only (no AI)"


def make_model(choice):
    """Return the model the sidebar asks for."""
    if choice == KEYWORDS_ONLY:
        return KeywordModel()
    return FallbackModel(OllamaModel(MODEL_NAME), KeywordModel())


def show(text):
    """Write text in the page. A $ is escaped so Streamlit does not read it as math."""
    st.markdown(text.replace("$", "\\$"))


create_tables(DB_FILE)
st.title("Techbot IT Chatbot")
choice = st.sidebar.radio("Model", [COURSE_MODEL, KEYWORDS_ONLY])
st.sidebar.caption(
    "If Ollama is not running, the keyword rules answer instead. "
    "They can look up departments, issue types, and troubleshooting information, but cannot approve assignment requests."
)

if "bot" not in st.session_state:
    tools = ITools(DB_FILE)
    st.session_state.bot = ITSupportbot("Techbot", INSTRUCTIONS, tools, KeywordModel())
bot = st.session_state.bot
bot.model = make_model(choice)

chat_tab, staff_tab = st.tabs(["Chat", "Staff"])

with chat_tab:
    for message in bot.history:
        if message["role"] != "tool":
            with st.chat_message(message["role"]):
                show(message["content"])
    user_message = st.chat_input(
        "Ask TechBot about ticket routing, troubleshooting, or assignment requests"
    )
    if user_message:
        with st.spinner("TechBot is thinking..."):
            bot.respond(user_message)
        st.rerun()

with staff_tab:
    if "notice" in st.session_state:
        st.success(st.session_state.notice)
        del st.session_state.notice

    st.subheader("Waiting for Approval")
    waiting = waiting_requests(DB_FILE)

    if waiting == []:
        st.write("Nothing is waiting.")

    for request in waiting:
        number = request["request_id"]
        text_col, approve_col, reject_col = st.columns([4, 1, 1])
        text_col.write(
            f"Request {number}: {request['issue_type']} to {request['recommended_department']}"
        )
        if approve_col.button("Approve", key=f"approve_{number}"):
            approve_request(DB_FILE, number)
            st.session_state.notice = f"Request {number} was approved."
            st.rerun()
        if reject_col.button("Reject", key=f"reject_{number}"):
            reject_request(DB_FILE, number)
            st.session_state.notice = f"Request {number} was rejected."
            st.rerun()

    st.subheader("Departments")
    st.dataframe(all_departments(DB_FILE))

    st.subheader("Issue Types by Department")
    st.dataframe(department_report(DB_FILE))

    st.subheader("Update Troubleshooting Questions")
    with st.form("update_questions"):
        issue_type = st.selectbox("Issue Type", issue_type(DB_FILE))
        question = st.text_input("New Troubleshooting Question")
        if st.form_submit_button("Save"):
            update_troubleshooting_question(DB_FILE, issue_type, question)
            st.session_state.notice = (
                f"Troubleshooting question for '{issue_type}' was updated."
            )
            st.rerun()
