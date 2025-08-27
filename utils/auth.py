from fastapi import Request, Depends
from sqlalchemy.orm import Session
from database.db import get_db
from models.user_model import User

def get_current_user(request: Request, db: Session = Depends(get_db)):
    user_id = request.session.get("user_id")
    if not user_id:
        return None
    return db.query(User).filter(User.user_id == user_id).first()
