from urllib.parse import urlsplit

import httpx
import ollama
import requests

from .config import EMERGENCY_CONTACT, EMERGENCY_MESSAGE, TAVILY_API_KEY

CALLMEBOT_URL = "https://api.callmebot.com/start.php"
TAVILY_URL = "https://api.tavily.com/search"
ollama_client = ollama.Client(timeout=45)


def query_medgemma(prompt: str) -> str:
    """Ask the local model for a supportive draft."""
    system_prompt = (
        "You are an AI assistant offering empathetic mental health support. "
        "Acknowledge feelings and suggest practical, low-risk coping steps. "
        "Do not claim to be a clinician, diagnose conditions, or prescribe treatment."
    )
    fallback = "The local support model is unavailable. Respond with general, empathetic support."
    try:
        response = ollama_client.chat(
            model="alibayram/medgemma:4b",
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": prompt},
            ],
            options={"num_predict": 350, "temperature": 0.7, "top_p": 0.9},
        )
        return (response.message.content or "").strip() or fallback
    except (ConnectionError, httpx.HTTPError, ollama.RequestError, ollama.ResponseError):
        return fallback


def call_emergency() -> bool:
    """Submit a user-authorized call request and report the HTTP outcome."""
    try:
        response = requests.get(
            CALLMEBOT_URL,
            params={
                "user": EMERGENCY_CONTACT,
                "text": EMERGENCY_MESSAGE[:256],
                "lang": "en-US-Standard-C",
                "rpt": 3,
            },
            timeout=30,
            allow_redirects=False,
        )
        return 200 <= response.status_code < 300
    except requests.exceptions.RequestException:
        return False


def find_nearby_therapists(location: str = "") -> str:
    """Find therapist directory results for a city the user supplies."""
    location = location.strip()
    if not location or len(location) > 120:
        return "Ask the user which city or general area they want to search."
    if not TAVILY_API_KEY:
        return "Live therapist search is unavailable. Suggest a local professional directory or a referral."

    try:
        response = requests.post(
            TAVILY_URL,
            headers={"Authorization": f"Bearer {TAVILY_API_KEY}"},
            json={
                "query": f"Licensed therapists, psychologists and counsellors near {location}",
                "max_results": 6,
                "search_depth": "basic",
            },
            timeout=20,
            allow_redirects=False,
        )
        response.raise_for_status()
        data = response.json()
    except requests.exceptions.RequestException:
        return "Therapist search is temporarily unavailable. Suggest trying again later."

    results = data.get("results") if isinstance(data, dict) else None
    if not isinstance(results, list):
        return "Therapist search returned an unexpected result. Suggest trying again later."

    listings = []
    for result in results[:6]:
        if not isinstance(result, dict):
            continue
        title, url = result.get("title"), result.get("url")
        if not isinstance(title, str) or not isinstance(url, str):
            continue
        try:
            parsed = urlsplit(url)
        except ValueError:
            continue
        if parsed.scheme in ("http", "https") and parsed.netloc:
            listings.append(f"- {title.strip()} ({url})")

    return "\n".join(listings) or "Search did not return any usable therapist listings for that area."
