from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from pydantic import BaseModel
from typing import List
from ..db import get_db, Base, engine
from ..models.ticket import Ticket

Base.metadata.create_all(bind=engine)
router = APIRouter(tags=["tickets"])

class TicketOut(BaseModel):
    id: int
    user_id: str
    subject: str
    status: str
    priority: str
    class Config:
        from_attributes = True

@router.get("/tickets", response_model=List[TicketOut])
def list_tickets(db: Session = Depends(get_db)):
    return db.query(Ticket).order_by(Ticket.id.desc()).all()
