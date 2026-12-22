import os

import requests
import streamlit as st

from backend.limits import MAX_HISTORY_CHARS
from backend.safety import CRISIS_REPLY, EMERGENCY_GUIDANCE, UNAVAILABLE, explicit_crisis

BACKEND_URL = (
    os.getenv("MENTAL_HEALTH_AGENT_BACKEND_URL")
    or os.getenv("SAFESPACE_BACKEND_URL")
    or "http://127.0.0.1:8000"
).rstrip("/")
ENABLE_TRUSTED_CONTACT_CALLS = os.getenv("ENABLE_TRUSTED_CONTACT_CALLS", "").strip().lower() == "true"


def request_reply(path, fallback, timeout, **kwargs):
    try:
        response = requests.post(f"{BACKEND_URL}/{path}", timeout=timeout, **kwargs)
        data = response.json()
    except (requests.RequestException, ValueError):
        return False, fallback
    if isinstance(data, dict):
        key = "response" if response.ok else "detail"
        if isinstance(data.get(key), str):
            return response.ok, data[key]
    return False, fallback


def chat_context(history):
    messages = []
    remaining = MAX_HISTORY_CHARS
    for entry in reversed(history):
        if entry["role"] != "user":
            continue
        if len(entry["content"]) > remaining or len(messages) == 12:
            break
        messages.append(entry)
        remaining -= len(entry["content"])
    return messages[::-1]


st.set_page_config(page_title="AI Mental Health Support Agent", layout="wide")
st.title("AI Mental Health Support Agent")
st.caption("AI for general emotional support. A qualified professional can help with diagnosis and treatment.")
st.info(EMERGENCY_GUIDANCE)
st.caption("Chat usually sends your current message and recent messages you wrote to OpenAI for safety screening and response generation. Avoid sharing identifying details.")

if "chat_history" not in st.session_state:
    st.session_state.chat_history = []

with st.sidebar:
    if st.button("Clear chat"):
        st.session_state.chat_history = []

    st.subheader("Therapist search")
    st.caption("Search sends the area you enter to Tavily. Check provider credentials and availability directly.")
    with st.form("therapist_search"):
        area = st.text_input("City or general area", max_chars=80)
        search_requested = st.form_submit_button("Search")
    if search_requested:
        if area.strip():
            ok, reply = request_reply("therapists", "Therapist search is unavailable.", 15, json={"area": area})
            (st.text if ok else st.error)(reply)
        else:
            st.error("Enter a city or general area.")

    if ENABLE_TRUSTED_CONTACT_CALLS:
        with st.expander("Call a trusted contact"):
            st.caption("This asks CallMeBot to call the configured Telegram contact.")
            with st.form("trusted_contact_call", clear_on_submit=True):
                token = st.text_input("Call token", type="password")
                call_requested = st.form_submit_button("Request Telegram call")
            if call_requested:
                if not token.strip():
                    st.error("Enter your call token.")
                else:
                    ok, reply = request_reply(
                        "emergency-call", "The call could not be confirmed.", 35,
                        headers={"Call-Token": token.strip()},
                    )
                    (st.info if ok else st.error)(reply)

for message in st.session_state.chat_history:
    with st.chat_message(message["role"]):
        st.text(message["content"])

if user_input := st.chat_input("What's on your mind today?", max_chars=4000):
    user_input = user_input.strip()
    if not user_input:
        st.stop()

    with st.chat_message("user"):
        st.text(user_input)

    history = chat_context(st.session_state.chat_history)
    with st.chat_message("assistant"), st.spinner("Preparing a reply..."):
        if explicit_crisis(user_input, history[-1]["content"] if history else ""):
            ok, answer = True, CRISIS_REPLY
        else:
            ok, answer = request_reply("ask", UNAVAILABLE, 35, json={"message": user_input, "history": history})
        if ok:
            st.text(answer)
            st.session_state.chat_history = (st.session_state.chat_history + [
                {"role": "user", "content": user_input},
                {"role": "assistant", "content": answer},
            ])[-24:]
        else:
            st.error(answer)
