from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from database.db import get_db
from models.messages_model import Message, MessageCreate, MessageOut

router = APIRouter(prefix="/messages", tags=["Messages"])

@router.post("/", response_model=MessageOut)
def send_message(msg: MessageCreate, db: Session = Depends(get_db)):
    new_message = Message(   # <-- Use the class, not the module
        sender_id=msg.sender_id,
        receiver_id=msg.receiver_id,
        content=msg.content
    )
    db.add(new_message)
    db.commit()
    db.refresh(new_message)
    return new_message


