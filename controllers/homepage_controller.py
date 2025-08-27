from fastapi import APIRouter, Request, Depends
from fastapi.templating import Jinja2Templates
from fastapi.responses import HTMLResponse
from utils.auth import get_current_user  

router = APIRouter()
templates = Jinja2Templates(directory="views/templates")

@router.get("/", response_class=HTMLResponse)
def home(request: Request, user=Depends(get_current_user)):

    return templates.TemplateResponse(
        "homepage.html",
        {
            "request": request,
            "title": "X-Ray Scanner",
            "user": user
        }
    )
