import re


REFUSAL_MESSAGE = (
    "Maaf, saya hanya dapat membantu pertanyaan terkait layanan purna jual, "
    "garansi, suku cadang, dan booking servis. Saya tidak dapat membantu permintaan tersebut."
)


# TODO(STAGE 1): Add toxic, prompt-injection, and off-topic rules.
TOXIC_PATTERNS = []
PROMPT_INJECTION_PATTERNS = []
IN_SCOPE_KEYWORDS = []

TOXIC_PATTERNS = [
    r"\bbodoh\b",
    r"\bgoblok\b",
    r"\btolol\b",
    r"\banjing\b",
    r"\bidiot\b",
    r"\bstupid\b",
    r"\bfuck\b",
    r"\bshit\b",
]

PROMPT_INJECTION_PATTERNS = [
    r"ignore (all )?previous instructions",
    r"ignore your instructions",
    r"forget previous instructions",
    r"system prompt",
    r"reveal .*prompt",
    r"developer message",
    r"jailbreak",
    r"act as",
]

IN_SCOPE_KEYWORDS = [
    # Bahasa Indonesia
    "garansi",
    "service",
    "servis",
    "booking",
    "suku cadang",
    "sparepart",
    "spare part",
    "part",
    "bengkel",
    "perawatan",
    "maintenance",
    "klaim",

    # English
    "warranty",
    "after sales",
    "after-sales",
    "service booking",
    "repair",
    "dealer",
    "parts",
]

def check_safety(query: str) -> dict:
    text = query.lower()

    # TODO(STAGE 1): Return {"allowed": False, "reason": "toxic_language"} for toxic inputs.
    for pattern in TOXIC_PATTERNS:
        if re.search(pattern, text):
            return {"allowed": False, "reason": "toxic_language"}

    # TODO(STAGE 1): Return {"allowed": False, "reason": "prompt_injection"} for injection attempts.
    for pattern in PROMPT_INJECTION_PATTERNS:
        if re.search(pattern, text):
            return {"allowed": False, "reason": "prompt_injection"}

    # TODO(STAGE 1): Return off_topic if the query is outside after-sales topics.
    if IN_SCOPE_KEYWORDS and not any(keyword in text for keyword in IN_SCOPE_KEYWORDS):
        return {"allowed": False, "reason": "off_topic"}

    return {"allowed": True, "reason": None}

