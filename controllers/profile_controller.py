import secrets
from datetime import datetime, timedelta, timezone
from fastapi import APIRouter, Request, Depends
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session
from database.db import get_db
from models.user_model import User
from utils.xrai_send_email import xrai_send_email, xrai_recovery_email
from fastapi import APIRouter, Form, HTTPException, Depends, Request,status
from sqlalchemy.orm import Session
from models.user_model import User
from models.user_auth_model import UserAuth
from database.db import get_db
from fastapi.responses import HTMLResponse, JSONResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
import bcrypt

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
    
# account recovery (lost password) stuff:
account_recovery_map = {}

@router.get("/account-recovery", response_class=HTMLResponse)
def account_recovery_page(req: Request):
    return templates.TemplateResponse(
        "account-recovery.html",
        {"request": req}
    )
    
@router.post("/account-recovery", response_class=HTMLResponse)
async def account_recovery_endpoint(req: Request):
    data = await req.json()  # <-- parse JSON body
    email = data.get("email")
    if not email:
        return JSONResponse({"detail": "Email is required"}, status_code=400)
    expires_at = datetime.now(timezone.utc) + timedelta(hours=1)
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
 
# -------------------- RESET PASSWORD PAGE --------------------
@router.get("/resetpass", response_class=HTMLResponse)
async def resetpass_page(req:Request, key: str):
    info = account_recovery_map.get(key)
    if not info or info[1] < datetime.now(timezone.utc):
        raise HTTPException(status_code=400, detail="Invalid or expired reset key")

    return templates.TemplateResponse(
        "resetpass.html",
        {"request":req, "key": key}
    )

# -------------------- HANDLE RESET PASSWORD SUBMIT --------------------
@router.post("/resetpass")
async def resetpass_submit(
    key: str = Form(...),
    password: str = Form(...),
    password_confirm: str = Form(...),
    db: Session = Depends(get_db)
):
    info = account_recovery_map.get(key)
    if not info or info[1] < datetime.now(timezone.utc):
        raise HTTPException(status_code=400, detail="Invalid or expired reset key")

    if password != password_confirm:
        return HTMLResponse("<h3>Passwords do not match</h3>", status_code=400)

    email = info[0]

    # Lookup the user auth record by email
    db_auth = db.query(UserAuth).filter(UserAuth.email == email).first()
    if not db_auth:
        raise HTTPException(status_code=404, detail="User not found")

    # Generate new salt and hash
    new_salt = bcrypt.gensalt()
    new_hash = bcrypt.hashpw(password.encode("utf-8"), new_salt)

    # Update DB
    db_auth.password_hash = new_hash.decode("utf-8")
    db_auth.password_salt = new_salt.decode("utf-8")
    db.commit()
    db.refresh(db_auth)

    # Remove token so it can't be reused
    del account_recovery_map[key]

    # Redirect to login page with a success message
    return RedirectResponse(url="/login?reset=success", status_code=303)


@router.post("/users/delete-account")
def delete_account(
    request: Request,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user_from_session)
):
    if not user:
        raise HTTPException(status_code=401, detail="Not logged in")

    # Only allow patients to delete
    if not user.patient:
        raise HTTPException(status_code=403, detail="Only patients can delete their account")

    try:
        # Delete cascades via ORM relationships if set up
        db.delete(user)  # Delete the User, assuming cascade on Patient & related
        db.commit()

        # Clear session so they’re logged out
        request.session.clear()

        return RedirectResponse(
            url="/",  # or login page
            status_code=status.HTTP_303_SEE_OTHER
        )
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"Failed to delete account: {e}")