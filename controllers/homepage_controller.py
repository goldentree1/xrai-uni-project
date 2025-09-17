from fastapi import APIRouter, Request, Depends
from fastapi.templating import Jinja2Templates
from fastapi.responses import HTMLResponse
from sqlalchemy.orm import Session
from utils.auth import get_current_user
from database.db import get_db

router = APIRouter()
templates = Jinja2Templates(directory="views/templates")


@router.get("/", response_class=HTMLResponse)
def home(request: Request, db: Session = Depends(get_db), current_user=Depends(get_current_user)):

    return templates.TemplateResponse(
        "homepage.html",
        {
            "request": request,
            "current_user": current_user,
            "title": "X-Ray Scanner",
            "db": db
        }
        )
