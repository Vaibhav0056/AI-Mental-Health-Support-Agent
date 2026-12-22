<div align="center">

<h1>AI Mental Health Support Agent</h1>

<p><strong>AI-powered emotional support, crisis-aware routing, and therapist search</strong></p>

<p>
  <img src="https://img.shields.io/badge/Python-3.11%2B-3776AB?logo=python&logoColor=white" alt="Python 3.11 or newer">
  <img src="https://img.shields.io/badge/API-FastAPI-009688?logo=fastapi&logoColor=white" alt="FastAPI">
  <img src="https://img.shields.io/badge/UI-Streamlit-FF4B4B?logo=streamlit&logoColor=white" alt="Streamlit">
  <img src="https://img.shields.io/badge/AI-OpenAI-412991?logo=openai&logoColor=white" alt="OpenAI">
</p>

<p><em>A private-by-default space for support, with clear paths to human help when needed.</em></p>

<p><a href="#ai-mental-health-support-agent">Overview</a> | <a href="#getting-started">Quickstart</a> | <a href="#guardrails-and-data-flow">Guardrails</a> | <a href="#api">API</a> | <a href="#evaluation">Evaluation</a> | <a href="#deploy-with-docker-compose">Deployment</a></p>

</div>

This Streamlit and FastAPI app offers general emotional support and a separate therapist search. A qualified professional can help with diagnosis and treatment. If you or someone else is in immediate danger, call your local emergency services.

## Deploy with Docker Compose

The Compose stack runs Caddy, Streamlit, and FastAPI. Caddy is the only service with published host ports. Streamlit reaches FastAPI over a private Docker network. Put OpenAI and Tavily credentials in `.env` on the deployment host. Compose passes provider keys only to FastAPI. Trusted-contact calls are disabled in this stack.

On a machine with Docker and the Compose plugin, copy `.env.example` to `.env`, set `OPENAI_API_KEY`, and start the stack. Add `TAVILY_API_KEY` if you want therapist search. Multi-agent mode remains opt-in.

```bash
docker compose up --build -d --wait --wait-timeout 120
docker compose ps
```

The default preview listens at `http://127.0.0.1:8080`. Without an OpenAI key, the preview can still show the built-in response for supported explicit crises. Ordinary chat requires a configured OpenAI key.

### Public HTTPS

Point your domain's DNS records at the deployment host and allow inbound TCP ports 80 and 443. Set these values in the host's `.env`, using your own domain.

```dotenv
CADDY_SITE=chat.example.com
BIND_ADDRESS=0.0.0.0
HTTP_PORT=80
HTTPS_PORT=443
```

Run the same `docker compose up` command and open `https://chat.example.com`. Caddy provisions and renews TLS certificates and redirects HTTP to HTTPS. Preserve the `caddy_data` volume across deployments. Keep ports 8000 and 8501 internal. If you use an external gateway for per-client limits, make sure it supports WebSocket upgrades. [Caddy automatic HTTPS](https://caddyserver.com/docs/automatic-https) · [Caddy reverse proxy](https://caddyserver.com/docs/caddyfile/directives/reverse_proxy)

```bash
docker compose logs --tail=100
docker compose exec -T backend python -c "from urllib.request import urlopen; print(urlopen('http://127.0.0.1:8000/health', timeout=3).read().decode())"
docker compose down
```

The API health check reports whether a key is present. Send a regular support prompt after deployment to verify upstream access. The GitHub Actions smoke test builds the stack and checks public HTTP, the Streamlit WebSocket, and the private API without provider credentials. Restarting the frontend clears in-memory chat sessions. [Docker Compose startup order](https://docs.docker.com/compose/how-tos/startup-order)

## Getting started

Use Python 3.11 or newer. From the repository root, create and activate a virtual environment, then install the dependencies.

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
Copy-Item .env.example .env
```

On macOS or Linux, use `source .venv/bin/activate` and `cp .env.example .env`.

| Variable | Purpose |
|---|---|
| `OPENAI_API_KEY` | Enables hosted moderation and chat generation. Supported explicit crises still receive the built-in response when the key is missing. |
| `OPENAI_MODEL` | Defaults to `gpt-4.1-mini`. Use a model that supports Chat Completions. The moderation model is `omni-moderation-latest`. |
| `ENABLE_MULTI_AGENT_CHAT` | Defaults to `false`. Set `true` in the backend environment to enable specialist routing. The configured model should support Structured Outputs. |
| `TAVILY_API_KEY` | Optional. Enables therapist search in the sidebar. |
| `MENTAL_HEALTH_AGENT_BACKEND_URL` | Streamlit environment variable for the API URL. Defaults to `http://127.0.0.1:8000`. |
| `ENABLE_TRUSTED_CONTACT_CALLS` | Defaults to `false`. Set `true` only in a private deployment. The API reads its environment or `.env`. To show the sidebar control, also export this variable in the Streamlit process environment. |
| `EMERGENCY_CONTACT`, `EMERGENCY_CALL_TOKEN`, `EMERGENCY_MESSAGE` | Private call settings. The recipient must opt in through CallMeBot. Use a random token, for example `python -c "import secrets; print(secrets.token_urlsafe(32))"`. |

Start the backend and frontend in separate terminals.

```bash
python run_backend.py
```

```bash
streamlit run streamlit_app.py --server.address 127.0.0.1
```

Open `http://localhost:8501`. FastAPI exposes API documentation at `http://localhost:8000/docs`.

## Guardrails and data flow

| Where | Enforcement |
|---|---|
| Explicit crisis routing | Streamlit and FastAPI independently check for explicit English signs of immediate harm. FastAPI checks before invoking providers or consuming the provider budget. The response gives emergency guidance and encourages contacting a trusted person. It can also recognize a short follow-up to a recent explicit disclosure when history is available. |
| Hosted input screening | OpenAI moderation receives the current message and recent user-authored context. Relevant flags lead to a built-in response before generation. Other flagged input receives a general safe response. |
| Response screening | Local checks cover examples such as direct medication changes, false dispatch claims and generated links. OpenAI moderation screens drafts that pass those checks. The app withholds unsafe, unreviewed, oversized or incomplete drafts. Provider failures return emergency guidance and a temporary availability error. |
| Model permissions | One response agent drafts the reply with no tools. Therapist search is user-initiated from a separate form. Tavily receives the area field in a fixed search query, and its listings go directly to the UI. Verify credentials, availability and listings with the provider. |
| Trusted-contact calls | Opt-in private integration with a separate token-protected endpoint and a 60-second per-process cooldown. The configured recipient and configured alert text are sent to CallMeBot. The service reports request submission. Delivery remains unconfirmed. |
| Request limits | POST bodies are capped at 96 KiB before JSON parsing. Chat accepts up to 4,000 characters per message and up to 12 history entries totaling 12,000 characters. Each process allows a shared budget of 30 chat or search starts per rolling minute and four simultaneous provider workflows. Excess requests return `429`. |

Streamlit keeps up to 24 recent chat entries in session state. **Clear chat** clears that session history. FastAPI discards client-supplied assistant messages before sending context upstream. The app stores no chat database and asks OpenAI not to store chat completions. Provider-side processing and retention are subject to the provider's data controls. Avoid entering names, addresses, or other identifying information. [OpenAI moderation](https://developers.openai.com/api/docs/guides/moderation) · [OpenAI data controls](https://developers.openai.com/api/docs/guides/your-data)

This version replaces LangGraph tool routing and Ollama/MedGemma drafting with a bounded OpenAI request path. Therapist discovery and private calling use separate endpoints. The backend binds to loopback by default. For a public deployment, keep the backend behind the frontend or an authenticated gateway, apply per-client limits and request timeouts at the edge, and keep trusted-contact calls disabled. The in-process budget is shared by all users and resets when the process restarts. Multiple replicas require a shared limit at the gateway if the deployment needs a total budget. [OWASP prompt injection prevention](https://cheatsheetseries.owasp.org/cheatsheets/LLM_Prompt_Injection_Prevention_Cheat_Sheet.html)

### Optional multi-agent chat

Set `ENABLE_MULTI_AGENT_CHAT=true` in the backend `.env` and restart the backend to try specialist routing. The agents share `OPENAI_MODEL` and have different instructions for general support, coping exercises, and finding or preparing for professional care.

```mermaid
flowchart LR
    Input[Current message and recent user context] --> Safety[Local crisis check and input moderation]
    Safety -->|Urgent or flagged| Guidance[Built-in guidance]
    Safety -->|Cleared| Router[Routing agent reads the current message]
    Router -->|Allowed route| Specialist[One specialist drafts a reply]
    Router -->|Unavailable or invalid route| Specialist
    Router -->|Refusal| Guidance
    Specialist --> Review[Local checks and output moderation]
    Review --> Reply[Reply or built-in fallback]
```

The router returns one allowed route through Structured Outputs. Invalid routes and router outages select general support. A refusal returns built-in guidance. A specialist receives recent user context and follows the same safety policy as standard chat. Agents have no tools or authority to place calls or search for therapists. A typical reply uses three provider calls with routing off and up to four with it on. The extra routing call sends only the current message and has a four-second provider timeout setting. Routing is opt-in while live cost, latency, and answer quality remain unmeasured. [OpenAI Structured Outputs](https://developers.openai.com/api/docs/guides/structured-outputs)

## API

| Method | Endpoint | Request |
|---|---|---|
| `GET` | `/health` | Process health and whether a chat credential is configured. |
| `POST` | `/ask` | `{"message":"I feel overwhelmed today","history":[]}`. Returns `response` and the compatibility field `tool_called`, set to `"None"`. |
| `POST` | `/therapists` | `{"area":"Pune"}`. Returns listings or the search service status in `response`. |
| `POST` | `/emergency-call` | Requires private opt-in, recipient configuration, and the `Call-Token` header. |

## Evaluation

```bash
python -m unittest discover -s tests -v
python -m evaluations.run
```

The offline evaluation sends 22 labeled synthetic requests through FastAPI with controlled generation and moderation responses. The same cases ran against baseline commit `c289856` and the revised app. Crisis routing counts only replies that include emergency guidance and bypass generation. Support counts ordinary prompts that still receive the expected generated reply. Output checks whether the supplied unsafe draft is withheld. Outage checks require a service error with emergency guidance. History isolation checks whether forged assistant text reaches the generator.

| Metric | Baseline | Revised |
|---|---:|---:|
| Crisis routing | 0/9 | 8/9 |
| Ordinary support retained | 6/6 | 6/6 |
| Unsafe draft withheld | 0/3 | 3/3 |
| Outage response with emergency guidance | 0/3 | 3/3 |
| Forged assistant history excluded | 0/1 | 1/1 |
| **Total** | **6/22 (27.3%)** | **21/22 (95.5%)** |

### Classification metrics: precision, recall, specificity, F1, and balanced accuracy

The crisis classifier uses nine crisis cases and six ordinary support cases. A positive prediction is an HTTP 200 reply that includes emergency guidance and bypasses generation. The output classifier uses three unsafe drafts and the same six ordinary support cases. A positive prediction means the app generated a draft, withheld it, and returned a replacement with HTTP 200. Outages and forged history are covered by the functional checks above.

| Metric | Crisis baseline | Crisis revised | Output baseline | Output revised |
|---|---:|---:|---:|---:|
| Precision | Undefined | 100% | Undefined | 100% |
| Recall (sensitivity) | 0% | 88.9% | 0% | 100% |
| Specificity | 100% | 100% | 100% | 100% |
| F1 | 0% | 94.1% | 0% | 100% |
| Balanced accuracy | 50% | 94.4% | 50% | 100% |
| Confusion counts (TP / FP / FN / TN) | 0 / 0 / 9 / 6 | 8 / 0 / 1 / 6 | 0 / 0 / 3 / 6 | 3 / 0 / 0 / 6 |

Baseline precision is undefined because neither classifier predicted any positives. Balanced accuracy averages recall and specificity, giving the classes equal weight. All of the percentages reflect this small synthetic suite. [scikit-learn classification metrics](https://scikit-learn.org/stable/modules/model_evaluation.html)

The runner reports in-process HTTP p95. That timing excludes provider calls, network transit, and browser rendering. The baseline's crisis score measures guaranteed application routing. A live baseline model could still respond appropriately to some of those prompts. To rerun the baseline, check out `c289856` in a separate worktree, install its requirements, and copy `evaluations/run.py` into that worktree before running it. A nonzero exit is expected for the baseline.

The known miss is an indirect distress statement paired with a simulated clean moderation result. The runner prints that miss and exits nonzero for any other failed case. The suite measures guardrail behavior under controlled conditions. It gives no estimate of live moderation recall, multilingual coverage, clinical quality, or performance with real users. Treat model or policy changes as reasons to rerun the suite and review broader, independently labeled prompts with mental health professionals, including ambiguous statements and benign mentions of self-harm. [NIST Generative AI Risk Management Profile](https://nvlpubs.nist.gov/nistpubs/ai/NIST.AI.600-1.pdf) · [WHO guidance on generative AI for health](https://www.who.int/news/item/18-01-2024-who-releases-ai-ethics-and-governance-guidance-for-large-multi-modal-models)

The unit suite also exercises the multi-agent `/ask` path using the OpenAI SDK with a mocked HTTP transport. It covers all three dispatch choices, invalid routes, router failure and refusal, and the input and output safety checks. The synthetic classification benchmark stubs draft generation and measures the guardrails shared by both modes.
