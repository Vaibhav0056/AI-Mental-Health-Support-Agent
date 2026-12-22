import os
from pathlib import Path

from dotenv import load_dotenv

project_root = Path(__file__).resolve().parents[1]
load_dotenv(project_root / "backend" / ".env")
load_dotenv(project_root / ".env")

DEFAULT_EMERGENCY_MESSAGE = (
    "This is an automated alert from AI Mental Health Support Agent. Someone you care about may need your help. "
    "Please reach out to them now."
)
EMERGENCY_CONTACT = os.getenv("EMERGENCY_CONTACT", "").strip()
EMERGENCY_CALL_TOKEN = os.getenv("EMERGENCY_CALL_TOKEN", "").strip()
ENABLE_TRUSTED_CONTACT_CALLS = os.getenv("ENABLE_TRUSTED_CONTACT_CALLS", "").strip().lower() == "true"
EMERGENCY_MESSAGE = os.getenv("EMERGENCY_MESSAGE", "").strip() or DEFAULT_EMERGENCY_MESSAGE
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "").strip()
OPENAI_MODEL = os.getenv("OPENAI_MODEL", "").strip() or "gpt-4.1-mini"
ENABLE_MULTI_AGENT_CHAT = os.getenv("ENABLE_MULTI_AGENT_CHAT", "").strip().lower() == "true"
TAVILY_API_KEY = os.getenv("TAVILY_API_KEY", "").strip()
