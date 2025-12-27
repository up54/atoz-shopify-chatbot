from sqlalchemy import Column, Integer, String, DateTime, Text
from datetime import datetime
from ..db import Base

class Ticket(Base):
    __tablename__ = "tickets"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(String, index=True, default="guest")
    subject = Column(String, default="Support request")
    status = Column(String, default="open")
    priority = Column(String, default="normal")
    created_at = Column(DateTime, default=datetime.utcnow)
    last_updated = Column(DateTime, default=datetime.utcnow)
    transcript = Column(Text, default="")
