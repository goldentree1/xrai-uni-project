from fastapi import APIRouter, Request, Form, Depends
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
from utils.auth import get_current_user
from models.user_model import update_user  

router = APIRouter()
templates = Jinja2Templates(directory="views/templates")


@router.get("/profile", response_class=HTMLResponse)
async def profile_get(request: Request, user=Depends(get_current_user)):
    if not user:
        return RedirectResponse(url="/login")
    return templates.TemplateResponse("profile.html", {"request": request, "user": user})


@router.post("/profile", response_class=HTMLResponse)
async def profile_post(
    request: Request,
    first_name: str = Form(...),
    last_name: str = Form(...),
    email: str = Form(...),
    user=Depends(get_current_user)
):
    if not user:
        return RedirectResponse(url="/login")
    
    await update_user(user.user_id, first_name, last_name, email)
    
    return RedirectResponse(url="/profile", status_code=303)
