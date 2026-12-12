# SafeSpace codebase guide

SafeSpace uses two processes. `frontend.py` renders chat and sends requests to FastAPI.
`main.py` launches the API on loopback. `backend/main.py` validates requests, invokes the graph
in a worker thread, and handles optional trusted-contact calls separately.

| File | Role |
| --- | --- |
| `backend/config.py` | Loads process environment and dotenv configuration. Existing environment variables take precedence, followed by `backend/.env` and then the root `.env`. |
| `backend/ai_agent.py` | Builds the LangGraph agent on first use. Reads the final AI message and the last tool result from the graph state. |
| `backend/tools.py` | Handles local MedGemma drafts, Tavily searches, and the CallMeBot HTTP request. |
| `frontend.py` | Holds Streamlit session history, sends bounded chat context, and prompts for a token before requesting a Telegram call. Renders chat as plain text. |
| `tests/test_app.py` | Tests FastAPI, LangGraph routing, external-provider fallbacks, and Streamlit history with mocked services. |

## HTTP endpoints

`GET /health` returns `status` and `chat_configured`. It checks whether the backend is running
and whether an OpenAI key has been supplied. Provider reachability is outside the health check.

`POST /ask` takes a nonblank `message` and an optional `history` array of up to 12 prior
`{"role": "user" | "assistant", "content": "..."}` entries. Each message is limited to 4,000 characters.
The response includes `response` and `tool_called`; the tool name is `"None"` for a direct reply.
A missing OpenAI key returns 503. An OpenAI error, exhausted graph, or empty result returns 502.
An unavailable Ollama model or Tavily search returns a tool fallback for the agent to use.

`POST /emergency-call` requires the `Call-Token` header and a configured recipient.
This route is independent of chat and has a per-process 60-second cooldown.
A 2xx response from CallMeBot reports only that the request reached the service.
The cooldown and local defaults are intended for a single-process demo.

## External data

OpenAI receives the user message, supplied history, and tool results. Ollama receives the support draft query.
Tavily receives a query based on a stated city or area. CallMeBot receives the recipient and configured alert
text during a requested call. SafeSpace does not request browser GPS or estimate location from the server IP.
