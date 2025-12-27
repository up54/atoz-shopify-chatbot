from typing import List, Dict, Tuple
import os
import time
from ..settings import settings
from .nlp import classify_intent, should_escalate
from .analytics import log_turn

SYSTEM_PROMPT = f"""You are a helpful, policy-aware customer support assistant for {settings.COMPANY_NAME}.
- Be concise, friendly, and professional.
- Cite sources when you use provided context: write (Source: <filename>).
- If you don't know, say so and propose next steps.
- Never invent order numbers or private data.
"""

def _mock_response(user_msg: str, intent: str, context: List[Dict]) -> str:
    snippet = " ".join(p.get("text","")[:150] for p in context[:2])
    base = f"Intent: {intent}. Here's what I found: {snippet} ..." if snippet else f"Intent: {intent}."
    return base + " If you share your order ID, I can check the status."

def answer(user_msg: str, intent: str, context: List[Dict], history: List[Dict]) -> Tuple[str, List[Dict]]:

    # --- Intent & confidence ---
    intent, confidence = classify_intent(user_msg)

    # 🔒 HARD STOP: informational queries should NEVER escalate
    if intent == "info":
        return (
            "AtoZ Shopify is an online store offering electronics and accessories such as "
            "earbuds, power banks, and smart devices. "
            "I can help you with products, orders, returns, and warranty information."
        ), context

    # 🔒 HARD STOP: product queries should NEVER escalate
    if intent == "product":
        # let normal RAG/OpenAI flow handle product questions
        pass

    # --- Escalation decision (only for support intents) ---
    extracted_order_id = None
    escalation_context = {
        "order_id": extracted_order_id,
        "user_id": "guest"
    }

    escalate = should_escalate(
        intent=intent,
        confidence=confidence,
        text=user_msg,
        context=escalation_context
    )

    if escalate:
        ticket_id = int(time.time()) % 10000
        reply = (
            f"I’ve created a support ticket #{ticket_id} and shared it with our team.\n"
            "A human specialist will contact you shortly. Thank you for your patience."
        )

        log_turn(
            user_id="guest",
            intent=intent,
            confidence=confidence,
            escalated=True
        )

        return reply, context
    # --- END ESCALATION DECISION ---
    # Use OpenAI if key present, else mock
    api_key = settings.OPENAI_API_KEY
    if not api_key:
        log_turn("guest", intent, confidence, False)
        return _mock_response(user_msg, intent, context), context

    try:
        from openai import OpenAI
        client = OpenAI(api_key=api_key)
        context_text = "\n\n".join([f"[{i+1}] ({p.get('source','')})\n{p.get('text','')}" for i,p in enumerate(context)])
        messages = [
            {"role": "system", "content": SYSTEM_PROMPT},
            *[{"role": m.role, "content": m.content} if isinstance(m, dict) else m for m in history],
            {"role": "user", "content": f"User intent: {intent}.\nContext:\n{context_text}\n\nUser message: {user_msg}\nAnswer with citations as (Source: filename)."}
        ]
        resp = client.chat.completions.create(model=settings.MODEL_NAME, messages=messages, temperature=0.2)
        text = resp.choices[0].message.content
        return text, context
    except Exception as e:
        return _mock_response(user_msg, intent, context) + f"\n(Note: fallback due to {e})", context
