from fastapi import APIRouter, Request
from fastapi.templating import Jinja2Templates
from fastapi.responses import HTMLResponse

router = APIRouter()

# Define templates here, no need to import from main
templates = Jinja2Templates(directory="views/templates")

@router.get("/signup", response_class=HTMLResponse)
async def register_form(request: Request):
    return templates.TemplateResponse("signup.html", {"request": request})
