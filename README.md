# AI Mental Health Support Agent

An AI-powered mental health support application built with **LangGraph, LangChain, and LLMs**, designed to facilitate emotional check-ins, provide supportive conversations, discover mental health professionals, and enable user-authorized trusted-contact alerts.

The system combines cloud-based LLM orchestration with local MedGemma inference to create a flexible, safety-conscious conversational support experience.

## Overview

The application provides three core capabilities:

- **AI-Powered Emotional Support:** Conversational check-ins with supportive responses generated through an LLM-powered agent.
- **Therapist Discovery:** Search for mental health professionals using location-based queries powered by Tavily.
- **Trusted Contact Alerts:** Request Telegram voice calls to a preconfigured trusted contact through a token-authorized workflow.

The application uses a Streamlit frontend and FastAPI backend, with LangGraph managing the conversational agent workflow.

## System Architecture

```mermaid
flowchart TD
    A[User] --> B[Streamlit Interface]
    B --> C[FastAPI Backend]
    C --> D[LangGraph Agent]
    
    D <--> E[OpenAI LLM]
    D --> F[Ollama / MedGemma]
    D --> G[Tavily Search]
    
    G --> H[Therapist Discovery]
    F --> I[Supportive Response]
    E --> I
    
    B --> J[Trusted Contact Request]
    J --> K[Token Authorization]
    K --> L[CallMeBot]
    L --> M[Telegram Voice Call]
```

## Key Features

### 1. Conversational AI Support
- AI-driven emotional check-ins and supportive conversations.
- LangGraph-based agent orchestration and tool routing.
- OpenAI-powered response generation.
- Local MedGemma inference through Ollama for supportive response drafting.

### 2. Therapist Discovery
- Search for mental health professionals based on user-provided locations.
- Live information retrieval through Tavily Search API.
- Returns relevant directory links for users to explore and verify.

### 3. Trusted Contact Integration
- User-initiated Telegram voice-call requests.
- Token-based authorization for emergency contact requests.
- Configurable trusted-contact details.
- Backend cooldown mechanism to limit repeated requests.

### 4. Backend & API Infrastructure
- FastAPI backend for conversational and contact-request endpoints.
- Pydantic-based request validation.
- Separate frontend and backend execution.
- Environment-based configuration and API credential management.

### 5. Testing & Reliability
- Automated tests for API validation and agent routing.
- Provider fallback testing.
- Authorization and rate-limiting tests.
- Streamlit session-history testing.

## Technology Stack

| Category | Technologies |
|---|---|
| Programming Language | Python 3.11+ |
| AI Orchestration | LangChain, LangGraph |
| LLM | OpenAI GPT-4.1-mini |
| Local Inference | Ollama, MedGemma |
| Search Integration | Tavily API |
| Backend | FastAPI, Uvicorn |
| Frontend | Streamlit |
| API Validation | Pydantic |
| External Integrations | CallMeBot, Telegram |
| Testing | Unittest, FastAPI TestClient, Streamlit AppTest |

## Project Structure

```text
AI-Mental-Health-Support-Agent/
│
├── backend/
│   ├── ai_agent.py       # Agent logic and tool routing
│   ├── config.py         # Environment configuration
│   ├── main.py           # FastAPI routes and request handling
│   └── tools.py          # External service integrations
│
├── tests/
│   └── test_app.py       # Automated test suite
│
├── streamlit_app.py      # Streamlit user interface
├── run_backend.py        # Backend launcher
├── requirements.txt      # Dependencies
├── pyproject.toml        # Project configuration
├── .env.example          # Environment template
└── README.md
```

## Getting Started

### Prerequisites

- Python 3.11 or newer
- OpenAI API key
- Tavily API key (for therapist discovery)
- Ollama (for local MedGemma inference)

### 1. Clone the Repository

```bash
git clone https://github.com/Vaibhav0056/AI-Mental-Health-Support-Agent.git

cd AI-Mental-Health-Support-Agent
```

### 2. Create a Virtual Environment

```bash
python -m venv .venv

# Windows
.venv\Scripts\activate

# macOS / Linux
source .venv/bin/activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure Environment Variables

Create a `.env` file using the provided template.

```env
OPENAI_API_KEY=your_openai_api_key
TAVILY_API_KEY=your_tavily_api_key

EMERGENCY_CONTACT=your_telegram_username
EMERGENCY_CALL_TOKEN=your_secret_token
```

Additional configuration options are documented in `.env.example`.

### 5. Configure Local MedGemma

Install and start Ollama, then pull the required model:

```bash
ollama pull alibayram/medgemma:4b
```

### 6. Run the Application

Start the FastAPI backend:

```bash
python run_backend.py
```

In a separate terminal, start the Streamlit frontend:

```bash
streamlit run streamlit_app.py
```

The application will be accessible through the local Streamlit URL.

## API Endpoints

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/health` | Backend health and configuration check |
| POST | `/ask` | Process conversational support requests |
| POST | `/emergency-call` | Submit an authorized trusted-contact call request |

Interactive API documentation is available at `/docs` when the FastAPI server is running.

## Running Tests

Execute the automated test suite:

```bash
python -m unittest discover -s tests -v
```

The tests cover API validation, agent routing, provider integrations, authorization, cooldown handling, and frontend session history.

## Safety & Responsible Use

- This application provides general conversational support and is not a substitute for licensed mental health professionals.
- It does not provide clinical diagnoses or replace professional treatment.
- Trusted-contact calls require explicit user action and authorization.
- Call submission does not guarantee that the recipient receives or answers the call.
- In an immediate emergency, contact local emergency services directly.

## Future Scope

Potential improvements include:
- Enhanced conversational memory and personalized support.
- Multilingual conversational capabilities.
- Expanded mental health resource integrations.
- Improved evaluation of response quality and safety.
- Additional monitoring and reliability mechanisms.

---

<div align="center">

**Built with AI, Agentic Workflows, and Responsible Engineering.**

</div>
