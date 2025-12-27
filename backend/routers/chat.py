from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from typing import List, Optional, Dict, Any
from ..db import get_db, Base, engine
from ..models.ticket import Ticket
from sqlalchemy.orm import Session
from ..services import nlp, rag, llm, guardrails, analytics
from ..settings import settings

Base.metadata.create_all(bind=engine)

router = APIRouter(tags=["chat"])

class Message(BaseModel):
    role: str
    content: str

class ChatRequest(BaseModel):
    user_id: str = "guest"
    messages: List[Message]
    metadata: Optional[Dict[str, Any]] = None

class ChatResponse(BaseModel):
    reply: str
    intent: str
    confidence: float
    citations: List[Dict[str, str]] = []
    escalated: bool = False
    ticket_id: Optional[int] = None

@router.post("/chat", response_model=ChatResponse)
def chat_endpoint(req: ChatRequest, db: Session = Depends(get_db)) -> ChatResponse:
    user_msg = req.messages[-1].content if req.messages else ""
    intent, conf = nlp.classify_intent(user_msg)

    # Fetch knowledge
    passages = rag.search(user_msg, k=4)

    # Draft answer
    draft, used_passages = llm.answer(user_msg, intent=intent, context=passages, history=req.messages[-settings.MAX_HISTORY:])

    # Guardrails
    ok, reason = guardrails.validate(draft)
    escalated = False
    ticket_id = None

    if not ok or conf < 0.45:
        escalated = True
        ticket = Ticket(user_id=req.user_id, subject=f"Escalation: {intent}", transcript=f"User: {user_msg}\nBot: {draft}", status="queued", priority="high")
        db.add(ticket); db.commit(); db.refresh(ticket)
        ticket_id = ticket.id
        reply = ("I'm routing this to a human specialist and created ticket #" + str(ticket.id) +
                 ". You'll be contacted shortly. Meanwhile, could you add any order ID or screenshots?")
    else:
        reply = draft

    # Analytics
    analytics.log_turn(user_id=req.user_id, intent=intent, confidence=conf, escalated=escalated)

    return ChatResponse(
        reply=reply,
        intent=intent,
        confidence=conf,
        citations=[{"source": p.get("source", ""), "text": p.get("text", "")} for p in used_passages],
        escalated=escalated,
        ticket_id=ticket_id
    )
