import re

def clean_text(t: str) -> str:
    t = re.sub(r"\s+", " ", t).strip()
    return t
