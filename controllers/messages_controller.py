from fastapi import APIRouter, Depends, Form, HTTPException, Request
from fastapi.responses import HTMLResponse
from sqlalchemy.orm import Session
from database.db import get_db
from models.messages_model import Message, MessageCreate, MessageOut
from models.user_model import User
from fastapi.templating import Jinja2Templates
from fastapi.encoders import jsonable_encoder
from fastapi.responses import JSONResponse


router = APIRouter(prefix="/messages", tags=["Messages"])

templates = Jinja2Templates(directory="views/templates")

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

@router.get("/{user_id}", response_model=list[MessageOut])
def get_messages(user_id: int, db: Session = Depends(get_db)):
    messages = db.query(Message).filter(   # <-- Use Message class
        (Message.sender_id == user_id) | (Message.receiver_id == user_id)
    ).order_by(Message.send_time).all()
    return messages

@router.get("/", response_class=HTMLResponse)
def list_users(request: Request, db: Session = Depends(get_db)):
    users = db.query(User).all()

    # Split users into two groups
    doctors = [u for u in users if u.doctor]
    patients = [u for u in users if u.patient]

    return templates.TemplateResponse(
        "message_people.html",
        {
            "request": request,
            "doctors": doctors,
            "patients": patients
        }
    )
    
@router.get("/chat/{user_id}/{other_user_id}")
async def chat_page(request: Request, user_id: int, other_user_id: int, db: Session = Depends(get_db)):
    """
    Load chat between logged-in user (user_id) and other_user_id
    """
    messages = db.query(Message).filter(
        ((Message.sender_id == user_id) & (Message.receiver_id == other_user_id)) |
        ((Message.sender_id == other_user_id) & (Message.receiver_id == user_id))
    ).order_by(Message.send_time).all()

    return templates.TemplateResponse(
        "chat.html",
        {
            "request": request,
            "messages": messages,
            "user_id": user_id,
            "other_user_id": other_user_id
        }
    )

@router.post("/chat/send")
async def send_chat_message(
    sender_id: int = Form(...),
    receiver_id: int = Form(...),
    content: str = Form(...),
    db: Session = Depends(get_db)
):
    msg = Message(sender_id=sender_id, receiver_id=receiver_id, content=content)
    db.add(msg)
    db.commit()
    db.refresh(msg)
    return {"status": "success", "message": "Message sent!"}

@router.get("/conversations/{user_id}", response_model=None)
def get_conversations(user_id: int, db: Session = Depends(get_db)):
    messages = db.query(Message).filter(
        (Message.sender_id == user_id) | (Message.receiver_id == user_id)
    ).all()

    user_ids = {msg.sender_id for msg in messages if msg.sender_id != user_id} | {
        msg.receiver_id for msg in messages if msg.receiver_id != user_id
    }

    other_users = db.query(User).filter(User.user_id.in_(user_ids)).all()
    return jsonable_encoder(other_users)

@router.get("/chat/check/{user_id}/{other_user_id}")
async def check_new_messages(user_id: int, other_user_id: int, last: str = "", db: Session = Depends(get_db)):
    """
    Check if there are any new messages since `last` timestamp.
    Returns HTML snippet and timestamp of the latest message.
    """
    # Query messages newer than `last`
    query = db.query(Message).filter(
        ((Message.sender_id == user_id) & (Message.receiver_id == other_user_id)) |
        ((Message.sender_id == other_user_id) & (Message.receiver_id == user_id))
    )
    if last:
        query = query.filter(Message.send_time > last)

    new_messages = query.order_by(Message.send_time).all()

    if not new_messages:
        return JSONResponse({"new_messages": False})

    # Render only the message divs using a partial template
    html = templates.get_template("chat_messages_partial.html").render(
        messages=new_messages,
        user_id=user_id
    )

    last_message_time = new_messages[-1].send_time

    return JSONResponse({
        "new_messages": True,
        "html": html,
        "last_message_time": str(last_message_time)
    })
