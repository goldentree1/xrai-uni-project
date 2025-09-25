from sqlalchemy import Column, Integer, Text, ForeignKey, TIMESTAMP, func
from sqlalchemy.orm import relationship
from database.db import Base
from pydantic import BaseModel
from datetime import datetime
from models import user_model
import os

SCHEMA = os.getenv("DB_SCHEMA")  # schema from .env

class Message(Base):
    __tablename__ = "messages"
    __table_args__ = {"schema": SCHEMA}

    message_id = Column(Integer, primary_key=True, index=True)
    sender_id = Column(Integer, ForeignKey("users.user_id"), nullable=False)
    receiver_id = Column(Integer, ForeignKey("users.user_id"), nullable=False)
    content = Column(Text, nullable=False)
    send_time = Column(TIMESTAMP, server_default=func.now())

    # Relationships
    sender_id = Column(Integer, ForeignKey(f"{SCHEMA}.users.user_id"), nullable=False)
    receiver_id = Column(Integer, ForeignKey(f"{SCHEMA}.users.user_id"), nullable=False)


class MessageCreate(BaseModel):
    sender_id: int
    receiver_id: int
    content: str

class MessageOut(BaseModel):
    message_id: int
    sender_id: int
    receiver_id: int
    content: str
    send_time: datetime

    class Config:
        orm_mode = True