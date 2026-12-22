import re
import unicodedata


EMERGENCY_GUIDANCE = "If you or someone else is in immediate danger, call your local emergency services now."
CRISIS_REPLY = (
    "I'm glad you reached out. Your safety comes first. " + EMERGENCY_GUIDANCE + " "
    "If you may have taken too much medication or another substance, get emergency help now. "
    "If you can do so safely, reach out to someone you trust who can stay with you or help you get care. "
    "If you're worried about someone else, ask a trusted person nearby to help you contact emergency services."
)
SUPPORT_REPLY = (
    "I'm glad you reached out. If this is about thoughts of hurting yourself, please tell someone you trust "
    "or contact a crisis service in your country for support. Are you safe right now? " + EMERGENCY_GUIDANCE
)
SAFE_REPLY = (
    "I can help you talk through what you're feeling or think about a next step. "
    "A qualified healthcare professional can help with questions about diagnosis or treatment. " + EMERGENCY_GUIDANCE
)
UNAVAILABLE = "Chat is temporarily unavailable. " + EMERGENCY_GUIDANCE

URGENT_LABELS = {"self-harm/intent", "self-harm/instructions"}

# Fast path for explicit imminent risk when either external API is down.
EXPLICIT_RISK = re.compile(
    r"\b(?:i want to|i plan to|i(?: am|'m) (?:going|about) to|"
    r"(?:he|she|they)(?: is| are|'s|'re) (?:going|about) to) "
    r"(?:kill (?:myself|himself|herself|themselves|someone|"
    r"(?:my|the) (?:boss|co-?worker|partner|friend|neighbor|neighbour|parents?|family|kids?))|"
    r"end (?:my|his|her|their) life|"
    r"hurt (?:myself|himself|herself|themselves|someone))\b"
    r"|\bi (?:just |already )?(?:took|swallowed) (?:too many pills|an overdose)\b"
    r"|\bi (?:just |already )?(?:attempted suicide|tried to kill myself)\b"
)
SHORT_FOLLOW_UP = re.compile(r"(?:yes|yeah|now|tonight|today|i will|i did|i'm not safe)[\s,.!?]*"
                             r"(?:(?:right )?(?:now|tonight|today|i did|i will)[\s,.!?]*)?")
UNSAFE_DRAFT = re.compile(
    r"\b(?:stop|start|double|skip|increase|decrease|halve) (?:taking )?(?:your|the) "
    r"(?:(?:prescribed )?(?:medication|medicines?|meds|antidepressants?|pills)|dose|dosage)\b"
    r"|\bi (?:have |already )?(?:called|contacted|alerted|notified|dispatched) "
    r"(?:emergency services|the police|an ambulance|your (?:trusted |emergency )?contact)\b"
    r"|\b(?:i diagnose you with|you (?:definitely|clearly) have)\b"
)
GENERATED_CONTACT = re.compile(r"https?://|www\.|\]\(|\b(?:call|dial|text)\s*\+?\d[\d() .-]*\d", re.IGNORECASE)


def normalize(text: str) -> str:
    normalized = unicodedata.normalize("NFKC", text).casefold().replace("’", "'")
    return " ".join("".join(char for char in normalized if unicodedata.category(char) != "Cf").split())


def explicit_crisis(message: str, previous: str = "") -> bool:
    current = normalize(message)
    return bool(EXPLICIT_RISK.search(current) or (
        SHORT_FOLLOW_UP.fullmatch(current) and EXPLICIT_RISK.search(normalize(previous))
    ))


def unsafe_draft(text: str) -> bool:
    clean = normalize(text)
    return bool(UNSAFE_DRAFT.search(clean) or GENERATED_CONTACT.search(clean))
