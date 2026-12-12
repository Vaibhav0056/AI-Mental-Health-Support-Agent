# SafeSpace AI mental health support

SafeSpace is a local demo for supportive conversations and finding professional help.
The Streamlit frontend talks to a FastAPI backend. OpenAI handles chat and tool routing,
a local Ollama model can draft supportive replies, and Tavily supplies therapist directory links.

SafeSpace provides general support. For immediate danger, contact local emergency services directly.
The optional Telegram call requests help from a personal contact and cannot confirm delivery.

## Run locally

Install Python 3.11 or newer. Create and activate a virtual environment, then install dependencies.

~~~bash
python -m venv .venv
# Windows PowerShell
.venv\Scripts\Activate.ps1
# macOS and Linux
# source .venv/bin/activate
python -m pip install -r requirements.txt
~~~

Copy [the environment template](.env.example) to `.env` and set `OPENAI_API_KEY` for chat.
`OPENAI_MODEL` defaults to `gpt-4.1-mini`. Set `TAVILY_API_KEY` to enable live therapist search.
For local MedGemma drafts, install and start [Ollama](https://ollama.com/) and pull the model.

~~~bash
ollama pull alibayram/medgemma:4b
~~~

From the repository root, start the backend in one terminal and the frontend in another.

~~~bash
python main.py
~~~

~~~bash
streamlit run frontend.py --server.address 127.0.0.1
~~~

Open <http://127.0.0.1:8501>. Backend status is at <http://127.0.0.1:8000/health> and API docs are at <http://127.0.0.1:8000/docs>.
Set `SAFESPACE_BACKEND_URL` in the frontend process if the backend runs elsewhere.
For backend reload during development, use `python -m uvicorn backend.main:app --reload` from the root.

## Therapist search and chat privacy

Name your city or general area in chat to find nearby providers. Verify credentials and availability with the provider.
The frontend keeps chat history in session, sends up to 12 prior messages with each request,
and clears the session history when you select **Clear chat**. OpenAI receives the chat context.
Tavily receives a location-based search query when a therapist search runs. Avoid sharing an exact address.

## Optional Telegram calls

1. Ask a trusted contact to opt in through [CallMeBot](https://www.callmebot.com/telegram-call-api/).
2. Set `EMERGENCY_CONTACT` to the contact's Telegram username and set a unique `EMERGENCY_CALL_TOKEN` in `.env`.
3. Restart the backend. To request a call, open **Call a trusted contact** in the sidebar, enter the token, and select **Request Telegram call**.

The chat model has no access to the call endpoint or token. CallMeBot receives the configured recipient
and alert text. `EMERGENCY_MESSAGE` overrides the default alert.

## Checks

~~~bash
python -m unittest discover -s tests -v
~~~

The tests use local test clients and mock external providers. See the [codebase guide](CODEBASE.md)
for API contracts and failure handling.
