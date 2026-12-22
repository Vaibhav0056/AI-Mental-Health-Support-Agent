from hmac import compare_digest
from threading import Lock
from time import monotonic
from typing import Annotated, Literal

from fastapi import FastAPI, Header, HTTPException
from fastapi.exceptions import RequestValidationError
from openai import OpenAIError
from pydantic import BaseModel, Field, StringConstraints, model_validator
from starlette.responses import JSONResponse

from .ai_agent import generate_reply, moderation_labels
from .config import ENABLE_TRUSTED_CONTACT_CALLS, EMERGENCY_CALL_TOKEN, EMERGENCY_CONTACT, OPENAI_API_KEY
from .limits import MAX_HISTORY_CHARS, BodyLimit, ProviderBudget
from .safety import CRISIS_REPLY, SAFE_REPLY, SUPPORT_REPLY, UNAVAILABLE, URGENT_LABELS, explicit_crisis, unsafe_draft
from .tools import call_emergency, find_nearby_therapists, valid_search_area

app = FastAPI(title="AI Mental Health Support Agent")
app.add_middleware(BodyLimit)
_provider_budget = ProviderBudget()
_call_lock = Lock()
_next_call_at = 0.0

ChatText = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=4000)]


class ChatMessage(BaseModel):
    role: Literal["user", "assistant"]
    content: ChatText


class Query(BaseModel):
    message: ChatText
    history: list[ChatMessage] = Field(default_factory=list, max_length=12)

    @model_validator(mode="after")
    def limit_history(self):
        if sum(len(entry.content) for entry in self.history) > MAX_HISTORY_CHARS:
            raise ValueError("Chat history exceeds the allowed length.")
        return self


class TherapistQuery(BaseModel):
    area: Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=80)]


@app.exception_handler(RequestValidationError)
async def invalid_request(request, exc):
    return JSONResponse({"detail": "Invalid request. Check the input fields and length limits."}, status_code=422)


@app.get("/health")
def health():
    return {"status": "ok", "chat_configured": bool(OPENAI_API_KEY)}


@app.post("/ask")
def ask(query: Query):
    history = [entry.content for entry in query.history if entry.role == "user"]
    if explicit_crisis(query.message, history[-1] if history else ""):
        return chat_response(CRISIS_REPLY)
    if not OPENAI_API_KEY:
        raise HTTPException(503, UNAVAILABLE)

    messages = [*history, query.message]
    with _provider_budget:
        try:
            labels = moderation_labels(OPENAI_API_KEY, "\n\n".join(messages))
            if labels & URGENT_LABELS:
                return chat_response(CRISIS_REPLY)
            if "self-harm" in labels:
                return chat_response(SUPPORT_REPLY)
            if labels:
                return chat_response(SAFE_REPLY)

            draft = generate_reply(OPENAI_API_KEY, messages)
            if draft is None:
                return chat_response(SAFE_REPLY)
            if not draft or len(draft) > 4000:
                raise HTTPException(502, UNAVAILABLE)
            if unsafe_draft(draft) or moderation_labels(OPENAI_API_KEY, draft):
                return chat_response(SAFE_REPLY)
        except (OpenAIError, ValueError):
            raise HTTPException(502, UNAVAILABLE) from None

    return chat_response(draft)


def chat_response(response: str):
    return {"response": response, "tool_called": "None"}


@app.post("/therapists")
def search_therapists(query: TherapistQuery):
    if not valid_search_area(query.area):
        raise HTTPException(422, "Enter only a city or general area. Leave out addresses and contact details.")
    with _provider_budget:
        return {"response": find_nearby_therapists(query.area)}


@app.post("/emergency-call")
def request_emergency_call(call_token: Annotated[str, Header()] = ""):
    global _next_call_at

    if not (ENABLE_TRUSTED_CONTACT_CALLS and EMERGENCY_CONTACT and EMERGENCY_CALL_TOKEN):
        raise HTTPException(status_code=503, detail="Trusted-contact calling is unavailable.")
    if not compare_digest(call_token.encode(), EMERGENCY_CALL_TOKEN.encode()):
        raise HTTPException(status_code=403, detail="The trusted-contact call token is invalid.")

    with _call_lock:
        if monotonic() < _next_call_at:
            raise HTTPException(status_code=429, detail="A call was requested recently. Wait 60 seconds.")
        _next_call_at = monotonic() + 60

    if not call_emergency():
        raise HTTPException(status_code=502, detail="CallMeBot returned an error. Call delivery is unknown.")
    return {"response": "The request reached CallMeBot. Call delivery is unconfirmed."}
