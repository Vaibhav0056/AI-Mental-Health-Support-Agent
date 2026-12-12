import os

import requests
import streamlit as st

BACKEND_URL = (
    os.getenv("MENTAL_HEALTH_AGENT_BACKEND_URL")
    or os.getenv("SAFESPACE_BACKEND_URL")
    or "http://127.0.0.1:8000"
).rstrip("/")

st.set_page_config(page_title="AI Mental Health Support Agent", layout="wide")
st.title("AI Mental Health Support Agent")
st.caption("AI mental health support. In immediate danger, contact local emergency services.")

if "chat_history" not in st.session_state:
    st.session_state.chat_history = []

with st.sidebar:
    st.subheader("Therapist search")
    st.write("Name your city or general area in chat to search for local therapists.")
    st.caption("Recent chat messages are sent to OpenAI. A therapist search sends the named area to Tavily.")
    if st.button("Clear chat"):
        st.session_state.chat_history = []

    with st.expander("Call a trusted contact"):
        st.caption("This asks CallMeBot to call your configured Telegram contact.")
        with st.form("trusted_contact_call", clear_on_submit=True):
            token = st.text_input("Call token", type="password")
            call_requested = st.form_submit_button("Request Telegram call")
        if call_requested:
            if not token.strip():
                st.error("Enter your call token.")
            else:
                try:
                    response = requests.post(
                        f"{BACKEND_URL}/emergency-call",
                        headers={"Call-Token": token.strip()},
                        timeout=35,
                    )
                    data = response.json()
                    if isinstance(data, dict) and response.ok and isinstance(data.get("response"), str):
                        st.info(data["response"])
                    else:
                        detail = data.get("detail") if isinstance(data, dict) else None
                        st.error(detail if isinstance(detail, str) else "The call could not be confirmed.")
                except (requests.RequestException, ValueError):
                    st.error("The call could not be confirmed.")

for message in st.session_state.chat_history:
    with st.chat_message(message["role"]):
        st.text(message["content"])

if user_input := st.chat_input("What's on your mind today?", max_chars=4000):
    user_input = user_input.strip()
    if not user_input:
        st.stop()

    with st.chat_message("user"):
        st.text(user_input)

    with st.chat_message("assistant"), st.spinner("Preparing a reply..."):
        try:
            response = requests.post(
                f"{BACKEND_URL}/ask",
                json={"message": user_input, "history": st.session_state.chat_history[-12:]},
                timeout=150,
            )
            data = response.json()
            if isinstance(data, dict) and response.ok and isinstance(data.get("response"), str):
                answer = data["response"]
                st.text(answer)
                st.session_state.chat_history.extend([
                    {"role": "user", "content": user_input},
                    {"role": "assistant", "content": answer[:4000]},
                ])
            else:
                detail = data.get("detail") if isinstance(data, dict) else None
                st.error(detail if isinstance(detail, str) else "The agent could not generate a reply.")
        except (requests.RequestException, ValueError):
            st.error("The chat service could not be reached. Check that the backend is running.")
