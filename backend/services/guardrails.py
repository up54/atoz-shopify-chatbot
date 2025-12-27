from typing import Tuple
import re

BLOCKLIST = [r"\bpassword\b", r"\bcredit card\b", r"\bodp\b"]
MAX_LEN = 1200

def validate(text: str) -> Tuple[bool, str]:
    if len(text) > MAX_LEN:
        return False, "too_long"
    for pat in BLOCKLIST:
        if re.search(pat, text, flags=re.I):
            return False, "sensitive_content"
    return True, "ok"
