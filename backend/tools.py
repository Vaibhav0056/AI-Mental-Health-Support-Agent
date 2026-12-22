from urllib.parse import urlsplit

import requests

from .config import EMERGENCY_CONTACT, EMERGENCY_MESSAGE, TAVILY_API_KEY

CALLMEBOT_URL = "https://api.callmebot.com/start.php"
TAVILY_URL = "https://api.tavily.com/search"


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


def valid_search_area(area: str) -> bool:
    return (0 < len(area) <= 80 and any(char.isalpha() for char in area)
            and all(char.isalpha() or char in " ,.-'’" for char in area))


def find_nearby_therapists(location: str = "") -> str:
    """Find therapist directory results for a city the user supplies."""
    location = location.strip()
    if not valid_search_area(location):
        return "Enter a city or general area."
    if not TAVILY_API_KEY:
        return "Live therapist search is unavailable. Try a local professional directory or ask for a referral."

    try:
        response = requests.post(
            TAVILY_URL,
            headers={"Authorization": f"Bearer {TAVILY_API_KEY}"},
            json={
                "query": f"Licensed therapists, psychologists and counsellors near {location}",
                "max_results": 6,
                "search_depth": "basic",
            },
            timeout=10,
            allow_redirects=False,
        )
        response.raise_for_status()
        data = response.json()
    except requests.exceptions.RequestException:
        return "Therapist search is temporarily unavailable. Please try again later."

    results = data.get("results") if isinstance(data, dict) else None
    if not isinstance(results, list):
        return "Therapist search returned an unexpected result. Please try again later."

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
        if parsed.scheme in ("http", "https") and parsed.hostname and not parsed.username and len(url) <= 400:
            clean_title = " ".join(title.split())[:160]
            if clean_title and not any(char.isspace() or ord(char) < 32 for char in url):
                listings.append(f"- {clean_title} ({url})")

    return "\n".join(listings) or "Search did not return any usable therapist listings for that area."
