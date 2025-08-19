from fastapi import APIRouter, Request
from fastapi.templating import Jinja2Templates
from fastapi.responses import HTMLResponse

router = APIRouter()

# Define templates here, no need to import from main
templates = Jinja2Templates(directory="views/templates")

@router.get("/", response_class=HTMLResponse)
def home(request: Request):
    return templates.TemplateResponse("homepage.html", {"request": request, "title": "X-Ray Scanner"})
