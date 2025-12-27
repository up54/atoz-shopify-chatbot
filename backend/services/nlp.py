from typing import Tuple, Dict
import re

INTENT_KEYWORDS = [
    (r"\b(refund|money back|chargeback)\b", "refund"),
    (r"\b(return|exchange|replace)\b", "return"),
    (r"\b(warranty|guarantee|defect)\b", "warranty"),
    (r"\b(order|track|shipment|delivery)\b", "order"),
    (r"\b(product|price|spec|feature)\b", "product"),
    (r"\b(help|support|issue|problem)\b", "complaint"),
]

def classify_intent(text: str) -> Tuple[str, float]:
    """
    Lightweight rule-based intent classifier.
    Returns (intent, confidence)
    """
    text_low = text.lower()

    for pattern, intent in INTENT_KEYWORDS:
        if re.search(pattern, text_low):
            return intent, 0.75

    # fallback
    return "info", 0.40

ESCALATION_INTENTS = {
    "refund",
    "return",
    "complaint",
    "agent",
    "human"
}

NON_ESCALATION_INTENTS = {
    "product",
    "info",
    "order",
    "warranty"
}

def should_escalate(
    *,
    intent: str,
    confidence: float,
    text: str,
    context: Dict
) -> bool:
    """
    Decide whether to escalate to human support.
    Amazon/Flipkart-style conservative escalation.
    """

    # Never escalate informational or product queries
    if intent in {"info", "product"}:
        return False

    text_low = text.lower()

    # 1️⃣ Explicit human request → escalate immediately
    if any(word in text_low for word in ["human", "agent", "representative", "executive"]):
        return True

    # 2️⃣ For support intents, ask for missing details first
    if intent in {"refund", "return"}:
        if not context.get("order_id"):
            return False  # ask for order ID first

    # 3️⃣ Escalate only if confidence is very low
    if confidence < 0.30 and intent in ESCALATION_INTENTS:
        return True

    # 4️⃣ Detect frustration / anger
    negative_cues = ["angry", "frustrated", "not happy", "bad service", "complaint"]
    if any(cue in text_low for cue in negative_cues):
        return True

    return False