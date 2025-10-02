import re

_PATTERNS = {
    "transaction_id": r"(txn[_\- ]?id[:= ]?\w+)",
    "upi_id": r"([a-z0-9.\-_]+@[a-z]+)",
    "ifsc": r"([A-Z]{4}0[0-9A-Z]{6})",
    "pan": r"([A-Z]{5}[0-9]{4}[A-Z])",
    "amount": r"(?:inr|rs|₹)\s?([0-9]+(?:\.[0-9]{1,2})?)",
    "date": r"(\b\d{4}-\d{2}-\d{2}\b|\b\d{2}/\d{2}/\d{4}\b)"
}

def extract_entities(text: str):
    out = {}
    for k, pat in _PATTERNS.items():
        m = re.findall(pat, text, flags=re.IGNORECASE)
        if m:
            out[k] = list(dict.fromkeys(m))[:10]
    return out
