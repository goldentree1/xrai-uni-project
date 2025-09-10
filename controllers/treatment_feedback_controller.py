from fastapi import APIRouter, Form
from fastapi.responses import HTMLResponse
from models.treatment_feedback_ai_model import generate_treatment_feedback
from fastapi.templating import Jinja2Templates
from fastapi import Request

router = APIRouter()
templates = Jinja2Templates(directory="views/templates")

@router.get("/feedback", response_class=HTMLResponse)
async def feedback_form(request: Request):
    return templates.TemplateResponse("treatmentFeedback.html", {"request": request, "result": None})

@router.post("/feedback", response_class=HTMLResponse)
async def feedback_submit(request: Request, description: str = Form(...)):
    ai_feedback = generate_treatment_feedback(description)
    return templates.TemplateResponse("treatmentFeedback.html", {"request": request, "result": ai_feedback})
