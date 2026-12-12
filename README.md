# AI Mental Health Support Agent

A local FastAPI and Streamlit application for AI-guided emotional check-ins, therapist discovery, and user-initiated Telegram alerts to a trusted contact.

[Project brief](#project-brief) · [Architecture](#architecture) · [Tech stack](#tech-stack) · [Codebase structure](#codebase-structure) · [Local setup](#local-setup) · [API reference](#api-reference) · [Testing and troubleshooting](#testing-and-troubleshooting)

## Project brief

The project brings conversational support and practical next steps into one interface. A user can describe how they are feeling, ask for therapists in a particular area, or request a call to a trusted contact through a separate control.

| Capability | How it works |
| --- | --- |
| Emotional check-ins | OpenAI generates the reply and can use a MedGemma draft from a local Ollama instance. |
| Therapist discovery | The agent uses the city or general area supplied in chat to retrieve directory links from Tavily. Users verify credentials and availability with the provider. |
| Trusted-contact alerts | The user enters a call token and requests a Telegram voice call to a preconfigured contact. The app reports the CallMeBot submission status. |

The app provides general support. In immediate danger, contact local emergency services directly. The trusted-contact feature cannot confirm that the recipient received or answered a call.

The [original project brief](ORIGINAL_PROJECT_BRIEF.pdf) by @AI.with.Hassan outlines the initial Streamlit, FastAPI, and MedGemma design, including Twilio calling. The current implementation uses CallMeBot for calls and Tavily for therapist search.

## Architecture

~~~mermaid
flowchart LR
    User["User"] --> UI["Streamlit interface"]
    UI -->|"POST /ask"| Chat["FastAPI chat route"]
    UI -->|"POST /emergency-call with Call-Token"| Call["FastAPI call route"]
    Chat --> Graph["LangChain agent on LangGraph"]
    Graph <-->|"Chat and tool routing"| OpenAI["OpenAI"]
    Graph -->|"Support draft"| Ollama["Ollama / MedGemma"]
    Graph -->|"Therapist directory search"| Tavily["Tavily"]
    Call -->|"Authorized request"| CallMeBot["CallMeBot"]
    CallMeBot -->|"Telegram voice call"| Contact["Trusted contact"]
~~~

The Streamlit interface and FastAPI server run as separate processes. For chat, FastAPI validates the request, runs the graph in a worker thread, and returns the final reply and the name of the last tool used. The graph is initialized on first use. The call route validates the token and applies a 60-second cooldown per backend process before submitting a call request. It runs outside the agent.

## Tech stack

| Layer | Technology |
| --- | --- |
| Runtime | Python 3.11+ |
| User interface | Streamlit |
| HTTP API and validation | FastAPI, Uvicorn, Pydantic |
| Agent execution | LangChain, LangGraph, OpenAI with `gpt-4.1-mini` by default |
| Local model | Ollama with `alibayram/medgemma:4b` |
| Therapist search | Tavily Search API |
| Trusted-contact voice calls | CallMeBot and Telegram |
| Configuration and tests | python-dotenv, unittest, FastAPI TestClient, Streamlit AppTest |

## Codebase structure

~~~text
.
├── backend/
│   ├── ai_agent.py           # Agent instructions, tool registration, and response parsing
│   ├── config.py             # Environment loading and defaults
│   ├── main.py               # Request schemas, chat and call routes, and health check
│   └── tools.py              # Ollama, Tavily, and CallMeBot integrations
├── tests/
│   └── test_app.py           # API, agent, tool, and Streamlit tests
├── .env.example             # Provider settings template
├── .gitignore               # Local files excluded from Git
├── ORIGINAL_PROJECT_BRIEF.pdf
├── pyproject.toml            # Project metadata and Python dependencies
├── README.md                 # Project and developer documentation
├── requirements.txt         # Dependencies for pip installation
├── run_backend.py           # Loopback API launcher
└── streamlit_app.py          # Chat UI, session history, and trusted-contact form
~~~

## Local setup

### Install dependencies

Run these commands from the repository root using Python 3.11 or newer.

**Windows PowerShell**

~~~powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
Copy-Item .env.example .env
~~~

**macOS or Linux**

~~~bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
cp .env.example .env
~~~

### Configure providers

Edit `.env` with the settings you need. For the backend, existing environment variables take precedence, followed by `backend/.env` and then the root `.env`.

| Variable | Purpose |
| --- | --- |
| `OPENAI_API_KEY` | Required to generate chat replies. |
| `OPENAI_MODEL` | Optional replacement for `gpt-4.1-mini`. |
| `TAVILY_API_KEY` | Enables live therapist search. |
| `EMERGENCY_CONTACT` | Telegram username of the trusted contact who opted in to CallMeBot. |
| `EMERGENCY_CALL_TOKEN` | Secret required to request a trusted-contact call. |
| `EMERGENCY_MESSAGE` | Optional text spoken during the call. The integration sends up to 256 characters. |
| `MENTAL_HEALTH_AGENT_BACKEND_URL` | Optional API base URL. Set it in the Streamlit process environment. The default is `http://127.0.0.1:8000`. |

For local support drafts, install and start [Ollama](https://ollama.com/), then pull the MedGemma model.

~~~bash
ollama pull alibayram/medgemma:4b
~~~

### Start both processes

Open two terminals in the repository root and activate the virtual environment in each.

| Process | Command | Address |
| --- | --- | --- |
| FastAPI | `python run_backend.py` | [Interactive API docs](http://127.0.0.1:8000/docs) · [Health check](http://127.0.0.1:8000/health) |
| Streamlit | `streamlit run streamlit_app.py --server.address 127.0.0.1` | [Open the app](http://127.0.0.1:8501) |

During backend development, use `python -m uvicorn backend.main:app --reload` to reload on code changes.

## Using the app

### Chat and therapist search

Start with a message such as “I’m feeling overwhelmed today” or “Find a therapist in Pune.” Use a city or general area for therapist search. Select **Clear chat** to remove the conversation from the current Streamlit session.

### Trusted-contact calls

1. Have your contact opt in through [CallMeBot](https://www.callmebot.com/telegram-call-api/).
2. Generate a unique token with `python -c "import secrets; print(secrets.token_urlsafe(32))"`. Set `EMERGENCY_CONTACT` and `EMERGENCY_CALL_TOKEN` in `.env`, then restart the backend.
3. In the sidebar, open **Call a trusted contact**, enter the token, and select **Request Telegram call**.

### Data sent to providers

| Provider | Data received |
| --- | --- |
| OpenAI | The current message, up to 12 prior messages supplied by Streamlit, and tool results used to generate the reply. |
| Ollama | The query used to draft a supportive response. |
| Tavily | A therapist search query built from the supplied city or area. |
| CallMeBot | The configured recipient and alert text after an authorized call request. |

## API reference

| Method and path | Request and response |
| --- | --- |
| `GET /health` | Returns `status` and `chat_configured`. The latter indicates whether an OpenAI key is set. Provider availability is outside this check. |
| `POST /ask` | Takes a nonblank `message` and optional `history` of up to 12 messages. History entries use `role` (`user` or `assistant`) and `content`. Each message is limited to 4,000 characters. Returns `response` and `tool_called`. The tool field contains the string `"None"` for a direct reply. |
| `POST /emergency-call` | Requires a `Call-Token` header and a configured recipient. Returns a message about submission to CallMeBot. |

## Testing and troubleshooting

~~~bash
python -m unittest discover -s tests -v
~~~

The suite covers API validation, graph routing, provider fallbacks, authorization and rate limiting for calls, and Streamlit session history. External services are mocked.

| Symptom | What to check |
| --- | --- |
| Streamlit cannot reach the API | Open `/health` and verify the frontend’s backend URL. |
| Chat returns `503` | Set `OPENAI_API_KEY` and restart the backend. |
| Chat returns `502` | Check OpenAI credentials and model access. The route also returns `502` if the graph reaches its execution limit or returns an empty reply. |
| MedGemma drafts are unavailable | Check that Ollama is running and the MedGemma model is installed. The agent receives a fallback when the local model is unavailable. |
| Therapist search is unavailable | Verify `TAVILY_API_KEY` and provide a city or general area. |
| A call returns `403`, `429`, or `503` | Check the token for `403`, wait for the cooldown after `429`, or configure the recipient and token for `503`. |
| A call returns `502` | CallMeBot reported an error. Delivery is unknown. |

When reporting a problem, include the affected route or screen, the expected result, and sanitized error output. Keep API keys, call tokens, recipient details, and chat content out of shared diagnostics.
