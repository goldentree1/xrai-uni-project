from fastapi import APIRouter, Request, Depends
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session
from database.db import get_db
from models.user_model import User

router = APIRouter()
templates = Jinja2Templates(directory="views/templates")


def get_current_user_from_session(request: Request, db: Session = Depends(get_db)):
    """Retrieve current user from session"""
    user_session = request.session.get("user")
    if not user_session:
        return None
    return db.query(User).filter(User.user_id == user_session["user_id"]).first()


@router.get("/profile", response_class=HTMLResponse)
def profile_page(request: Request, user: User = Depends(get_current_user_from_session)):
    if not user:
        return HTMLResponse("Not logged in", status_code=401)

    return templates.TemplateResponse(
        "profile.html",
        {"request": request, "user": user}
    )

@router.get("/profile/changepass", response_class=HTMLResponse)
def profile_changepass_page(req:Request, user: User = Depends(get_current_user_from_session)):
    if not user:
        return HTMLResponse("Not logged in", status_code=401)
    
    return templates.TemplateResponse(
        "changepass.html",
        {"request": req, "user": user}
    )