import secrets
from datetime import datetime, timedelta
from fastapi import APIRouter, Request, Depends
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session
from database.db import get_db
from models.user_model import User
import os
from sendgrid import SendGridAPIClient
from sendgrid.helpers.mail import Mail
from utils.xrai_send_email import xrai_send_email, xrai_recovery_email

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
def profile_changepass_page(req: Request, user: User = Depends(get_current_user_from_session)):
    if not user:
        return HTMLResponse("Not logged in", status_code=401)

    return templates.TemplateResponse(
        "changepass.html",
        {"request": req, "user": user}
    )
    
account_recovery_map = {}

@router.get("/account-recovery", response_class=HTMLResponse)
def account_recovery_page(req: Request):
    return templates.TemplateResponse(
        "account-recovery.html",
        {"request": req}
    )
    
@router.post("/account-recovery", response_class=HTMLResponse)
def account_recovery_endpoint(req: Request):
    print(req.body)
    email = "elliott.b1097@gmail.com"
    expires_at = datetime.utcnow() + timedelta(hours=1)
    key = secrets.token_urlsafe(32)
    account_recovery_map[key] = (email, expires_at)
    success = xrai_send_email(email, "XRAI Account Recovery", xrai_recovery_email(key))
    print(account_recovery_map)
    if success:
        return JSONResponse(
            {"detail": "Password recovery email sent", "success": success}, 
            status_code=200
        )
    else:
        return JSONResponse(
            {"detail": "Failed to send recovery email", "success": success}, 
            status_code=500
        )
 