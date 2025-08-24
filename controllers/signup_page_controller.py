from fastapi import APIRouter, Request, Depends
from fastapi.templating import Jinja2Templates
from fastapi.responses import HTMLResponse
from models.user_model import HealthcareProvider
from sqlalchemy.orm import Session
from database.db import get_db



router = APIRouter()

# Define templates here, no need to import from main
templates = Jinja2Templates(directory="views/templates")

@router.get("/signup", response_class=HTMLResponse)
async def register_form(request: Request):
    return templates.TemplateResponse("signup.html", {"request": request})

@router.get("/providers")
def get_providers(db: Session = Depends(get_db)):
    providers = db.query(HealthcareProvider).all()
    return [{"healthcare_id": p.healthcare_id, "healthcare_name": p.healthcare_name} for p in providers]