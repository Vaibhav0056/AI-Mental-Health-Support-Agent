 <div align="center">

# AI Mental Health Support Agent

### AI-powered emotional support, therapist discovery & trusted-contact assistance

![Python](https://img.shields.io/badge/Python-3.11+-3776AB?style=flat&logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-009688?style=flat&logo=fastapi&logoColor=white)
![Streamlit](https://img.shields.io/badge/Streamlit-FF4B4B?style=flat&logo=streamlit&logoColor=white)
![LangGraph](https://img.shields.io/badge/LangGraph-1C3C3C?style=flat)
![OpenAI](https://img.shields.io/badge/OpenAI-412991?style=flat&logo=openai&logoColor=white)
![Ollama](https://img.shields.io/badge/Ollama-000000?style=flat&logo=ollama&logoColor=white)
![MedGemma](https://img.shields.io/badge/MedGemma-4285F4?style=flat)
![Tavily](https://img.shields.io/badge/Tavily-0EA5E9?style=flat)

*Combining conversational AI, specialized language models, and real-world integrations to make mental health support more accessible.*

[Overview](#overview) · [Architecture](#architecture) · [Features](#key-features) · [Tech Stack](#tech-stack) · [Quickstart](#getting-started) · [API](#api-reference) · [Roadmap](#future-scope)

</div>

---

## Overview

The AI Mental Health Support Agent is a conversational application designed to provide general emotional support and help users access relevant mental health resources.

It combines agentic LLM orchestration, specialized local model inference, web search, and external communication integrations within a unified application.

The platform focuses on three primary capabilities:

- **Emotional Support:** AI-powered conversations and emotional check-ins using LLM-based response generation.
- **Therapist Discovery:** Search for mental health professionals and relevant resources using location-based web queries.
- **Trusted Contact Assistance:** User-initiated Telegram voice-call requests to a preconfigured trusted contact through an authorized workflow.

The application is built with a Streamlit frontend, FastAPI backend, and LangGraph-based agent orchestration.

## Architecture

The system separates conversational reasoning, specialized model inference, external search, and trusted-contact communication into distinct components.

```mermaid
flowchart TD
    A[User] --> B[Streamlit Interface]
    B --> C[FastAPI Backend]

    C --> D[LangGraph Agent]

    D <--> E[OpenAI LLM]
    D --> F[Ollama / MedGemma]
    D --> G[Tavily Search]

    F --> H[Supportive Response Draft]
    E --> I[Response Generation]
    H --> I

    G --> J[Therapist Discovery]
    J --> I

    B --> K[Trusted Contact Request]
    K --> L[Token Authorization]
    L --> M[FastAPI Call Endpoint]
    M --> N[CallMeBot]
    N --> O[Telegram Voice Call]
```

### Component Responsibilities

| Component | Responsibility |
|---|---|
| Streamlit | Conversational interface and trusted-contact request UI |
| FastAPI | API endpoints, request validation, and backend orchestration |
| LangGraph | Agent workflow and tool routing |
| OpenAI | Conversational response generation and reasoning |
| MedGemma | Local supportive-response drafting through Ollama |
| Tavily | Therapist and mental health resource discovery |
| CallMeBot | Authorized Telegram voice-call integration |

The trusted-contact calling workflow operates separately from the conversational agent.

## Key Features

### 1. AI-Powered Emotional Support

- Conversational emotional check-ins.
- LLM-powered supportive response generation.
- Specialized MedGemma inference through a local Ollama instance.
- OpenAI-based agent reasoning and tool routing.
- Conversation history maintained through Streamlit session state.

### 2. Therapist Discovery

- Search for therapists using a user-provided city or general location.
- Live web retrieval through Tavily Search API.
- Relevant directory and resource links.
- Users can independently verify professional credentials and availability.

### 3. Trusted Contact Integration

- User-initiated Telegram voice-call requests.
- Token-based authorization.
- Configurable trusted-contact details.
- Backend cooldown mechanism to prevent repeated requests.
- Call submission status returned by the backend.

### 4. Backend & API Infrastructure

- FastAPI-powered backend architecture.
- Pydantic-based request validation.
- Independent frontend and backend processes.
- Environment-based configuration and credential management.
- Health-check endpoint and interactive API documentation.

### 5. Reliability & Testing

- Automated API validation tests.
- Agent routing and provider fallback tests.
- Trusted-contact authorization and cooldown tests.
- Streamlit session-history testing.
- External service integrations mocked during testing.

## Tech Stack

| Category | Technologies |
|---|---|
| Language | Python 3.11+ |
| Agent Orchestration | LangChain, LangGraph |
| LLM | OpenAI GPT-4.1-mini |
| Specialized Model | MedGemma |
| Local Inference | Ollama |
| Web Search | Tavily API |
| Backend | FastAPI, Uvicorn |
| Frontend | Streamlit |
| Validation | Pydantic |
| Communication | CallMeBot, Telegram |
| Configuration | python-dotenv |
| Testing | unittest, FastAPI TestClient, Streamlit AppTest |

## Project Structure

```text
AI-Mental-Health-Support-Agent/
│
├── backend/
│   ├── ai_agent.py       # Agent logic and tool routing
│   ├── config.py         # Environment configuration
│   ├── main.py           # FastAPI endpoints
│   └── tools.py          # External service integrations
│
├── tests/
│   └── test_app.py       # Automated test suite
│
├── .env.example          # Environment variables template
├── pyproject.toml        # Project configuration
├── requirements.txt      # Dependencies
├── run_backend.py        # Backend launcher
├── streamlit_app.py      # Streamlit frontend
└── README.md
```

## Getting Started

### Prerequisites

- Python 3.11 or newer
- OpenAI API key
- Tavily API key (for therapist discovery)
- Ollama installed locally (for MedGemma inference)

### 1. Clone the Repository

```bash
git clone https://github.com/Vaibhav0056/AI-Mental-Health-Support-Agent.git

cd AI-Mental-Health-Support-Agent
```

### 2. Create a Virtual Environment

**Windows:**

```bash
python -m venv .venv
.venv\Scripts\Activate.ps1
```

**macOS / Linux:**

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 3. Install Dependencies

```bash
python -m pip install -r requirements.txt
```

### 4. Configure Environment Variables

Copy the example environment file:

```bash
# Windows
Copy-Item .env.example .env

# macOS / Linux
cp .env.example .env
```

Configure the required credentials:

```env
OPENAI_API_KEY=your_openai_api_key
OPENAI_MODEL=gpt-4.1-mini

TAVILY_API_KEY=your_tavily_api_key

EMERGENCY_CONTACT=your_telegram_username
EMERGENCY_CALL_TOKEN=your_secret_token
```

Additional optional settings are available in `.env.example`.

### 5. Configure MedGemma

Install Ollama and download the configured MedGemma model:

```bash
ollama pull alibayram/medgemma:4b
```

Ensure Ollama is running before using local model inference.

### 6. Start the Backend

Open a terminal and execute:

```bash
python run_backend.py
```

For development with automatic reload:

```bash
python -m uvicorn backend.main:app --reload
```

### 7. Start the Frontend

Open another terminal:

```bash
streamlit run streamlit_app.py --server.address 127.0.0.1
```

The application will be available at:

```text
http://localhost:8501
```

FastAPI documentation:

```text
http://localhost:8000/docs
```

## API Reference

| Method | Endpoint | Description |
|---|---|---|
| GET | `/health` | Backend health and configuration status |
| POST | `/ask` | Process conversational support requests |
| POST | `/emergency-call` | Submit an authorized trusted-contact call request |

### Request Examples

**Conversational Support**

```json
{
  "message": "I'm feeling overwhelmed today",
  "history": []
}
```

**Trusted Contact Request**

```http
POST /emergency-call
Call-Token: your_secret_token
```

The trusted-contact endpoint requires a configured recipient and valid authorization token.

## Testing

Run the automated test suite:

```bash
python -m unittest discover -s tests -v
```

The tests cover:

- API request validation.
- LangGraph agent routing.
- External provider integrations and fallback handling.
- Trusted-contact authorization.
- Cooldown and rate-limiting behaviour.
- Streamlit session history.

External integrations are mocked during automated tests.

## Safety & Responsible Use

This project is intended for general emotional support and educational experimentation.

- It does not provide clinical diagnoses or replace professional mental health care.
- AI-generated responses should not be treated as medical advice.
- Therapist listings and professional credentials should be independently verified.
- Trusted-contact calls require explicit user action and authorization.
- Call submission does not guarantee successful delivery or that the recipient answers.
- In an immediate emergency, contact local emergency services directly.

## Future Scope

Potential areas for further development:

- Enhanced conversational memory and personalization.
- Multilingual support.
- Expanded mental health resource integrations.
- Improved response evaluation and safety mechanisms.
- Voice-based conversational interaction.
- Containerized deployment and scalability improvements.

---

<div align="center">

### Built with AI, Agentic Workflows & Responsible Engineering

*Technology should make meaningful support more accessible.*

</div>
