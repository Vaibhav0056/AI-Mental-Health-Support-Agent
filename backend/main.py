from hmac import compare_digest
from threading import Lock
from time import monotonic
from typing import Annotated, Literal

from fastapi import FastAPI, Header, HTTPException
from langgraph.errors import GraphRecursionError
from openai import OpenAIError
from pydantic import BaseModel, Field, StringConstraints

from .ai_agent import get_graph, parse_response
from .config import EMERGENCY_CALL_TOKEN, EMERGENCY_CONTACT, OPENAI_API_KEY
from .tools import call_emergency

app = FastAPI(title="AI Mental Health Support Agent")
_call_lock = Lock()
_next_call_at = 0.0

ChatText = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=4000)]


class ChatMessage(BaseModel):
    role: Literal["user", "assistant"]
    content: ChatText


class Query(BaseModel):
    message: ChatText
    history: list[ChatMessage] = Field(default_factory=list, max_length=12)


@app.get("/health")
def health():
    return {"status": "ok", "chat_configured": bool(OPENAI_API_KEY)}


@app.post("/ask")
def ask(query: Query):
    if not OPENAI_API_KEY:
        raise HTTPException(status_code=503, detail="Chat is unavailable until OPENAI_API_KEY is set.")

    messages = [(entry.role, entry.content) for entry in query.history]
    messages.append(("user", query.message))

    try:
        result = get_graph().invoke({"messages": messages}, config={"recursion_limit": 12})
    except (OpenAIError, GraphRecursionError):
        raise HTTPException(status_code=502, detail="The chat service is temporarily unavailable.")

    tool_called, response = parse_response(result["messages"])
    if not response:
        raise HTTPException(status_code=502, detail="The chat service returned an empty response.")
    return {"response": response, "tool_called": tool_called}


@app.post("/emergency-call")
def request_emergency_call(call_token: Annotated[str, Header()] = ""):
    global _next_call_at

    if not (EMERGENCY_CONTACT and EMERGENCY_CALL_TOKEN):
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
